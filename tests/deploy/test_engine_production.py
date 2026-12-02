import base64
import hashlib
import importlib.util
import io
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("production_deploy", ROOT / "deploy/production-deploy.py")
production = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(production)


class ProductionTests(unittest.TestCase):
    def test_pins_only_the_systemd_scope_of_the_selected_engine_pid(self):
        cid = "d" * 64
        unit = f"docker-{cid}.scope"
        group = f"/system.slice/{unit}".encode()
        container = {"Id": cid, "State": {"Pid": 123}}
        for observed in (group, b"/system.slice/unrelated.scope"):
            with (
                self.subTest(observed=observed),
                patch.object(Path, "read_bytes", return_value=b"0::" + observed + b"\n"),
                patch.object(production, "run", side_effect=[group, b"infinity", b"", b"0"]) as run,
            ):
                if observed != group:
                    with self.assertRaisesRegex(production.DeploymentError, "no limits changed"):
                        production.pin_swap_scope(container)
                    self.assertEqual(run.call_count, 1)
                else:
                    self.assertTrue(production.pin_swap_scope(container))
                    self.assertEqual(run.call_args_list[2].args[0], [
                        "systemctl", "set-property", "--runtime", unit, "MemorySwapMax=0",
                    ])

    def test_swap_repair_is_targeted_and_idempotent(self):
        image = "ghcr.io/novlearn/novlearn-engine-host@sha256:" + "a" * 64
        archive, token = "b" * 64, "c" * 64
        manifest = b"reviewed compose"
        compose_hash = hashlib.sha256(manifest).hexdigest()
        container = {
            "Id": "production-id", "Image": "runtime-id", "State": {"Pid": 123},
            "Config": {"Env": [f"ENGINE_ARTIFACT_SHA256={archive}", f"ENGINE_API_TOKEN={token}"]},
        }
        config = f"ENGINE_IMAGE={image}\nHOST_PORT=3152\nENGINE_API_TOKEN={token}\n".encode()
        for before in (b"max", b"0", b"wrong-archive", b"not-repaired"):
            with (
                self.subTest(before=before),
                patch.object(production, "trusted_file", return_value=manifest),
                patch.object(production, "snapshot", return_value=config),
                patch.object(production, "qualified_container", return_value=container),
                patch.object(production, "pin_swap_scope", return_value=False) as pin,
                patch.object(production, "effective_swap", side_effect=[before, before if before == b"not-repaired" else b"0"]),
                patch.object(production, "run", side_effect=[b"true", b""]),
                patch.object(production, "probe") as probe,
                redirect_stdout(io.StringIO()) as output,
            ):
                args = ("production", image, "d" * 64 if before == b"wrong-archive" else archive, compose_hash, b"e30=")
                if before in (b"wrong-archive", b"not-repaired"):
                    with self.assertRaises(production.DeploymentError):
                        production.repair_swap(*args)
                    probe.assert_not_called()
                else:
                    production.repair_swap(*args)
                    probe.assert_called_once_with(3152, token, archive, {})
                if before == b"wrong-archive":
                    pin.assert_not_called()
                if before in (b"max", b"not-repaired"):
                    self.assertEqual(production.run.call_args.args[0], [
                        "docker", "update", "--memory", "402653184", "--memory-swap", "402653184", "production-id",
                    ])
                else:
                    production.run.assert_not_called()
                self.assertNotIn(token, output.getvalue())

    def test_helper_failure_reports_only_allowlisted_phase(self):
        helper = Path("helper")
        result = subprocess.CompletedProcess(
            [], 1, b"ENGINE_DEPLOY_PHASE=registry-login\nENGINE_DEPLOY_PHASE=private-data\n",
            b"private diagnostic",
        )
        with patch.object(production.subprocess, "run", return_value=result):
            with self.assertRaises(production.DeploymentError) as error:
                production.deploy_image(helper, "image", b"private credential")
        self.assertEqual(str(error.exception), "Production helper failed at registry-login (exit 1).")

    def test_synthetic_grade_and_negative_probes(self):
        archive, token = "a" * 64, "b" * 64

        def respond(port, path, payload=None, token=None, archive=None):
            self.assertEqual(port, 3152)
            if path == "/healthz":
                return 200, None, {"status": "ok"}
            if token is None:
                return 401, archive, {"error": "unauthorized"}
            if archive != "a" * 64:
                return 409, archive, {"error": "archive-mismatch"}
            self.assertEqual(token, "b" * 64)
            if payload["operation"] == "instantiateExercise":
                value = {"ok": True, "value": {"schemaVersion": 5}}
            else:
                self.assertEqual(payload["operation"], "gradeAnswer")
                self.assertEqual(payload["payload"]["official"], {"schemaVersion": 5})
                self.assertEqual(payload["payload"]["submission"]["answer"]["source"], "4")
                value = {"state": "correct"}
            return 200, archive, {"ok": True, "requestId": payload["requestId"], "value": value}

        output = io.StringIO()
        with patch.object(production, "http", side_effect=respond) as http, redirect_stdout(output):
            production.probe(3152, token, archive, {})
        self.assertEqual(http.call_count, 5)
        self.assertIn("without token=401; wrong archive=409", output.getvalue())
        self.assertNotIn(token, output.getvalue())

    def test_mismatched_response_identity_fails_before_using_answer(self):
        with patch.object(production, "http", side_effect=[
            (200, None, {"status": "ok"}),
            (200, "b" * 64, {"ok": True}),
        ]):
            with self.assertRaisesRegex(production.DeploymentError, "instantiateExercise"):
                production.probe(3152, "c" * 64, "a" * 64, {})

    def test_first_deployment_restores_initial_files_and_removes_only_production(self):
        with tempfile.TemporaryDirectory() as directory:
            env = Path(directory) / ".env"
            rollback = Path(directory) / ".env.rollback"
            env.write_bytes(b"new")
            rollback.write_bytes(b"generated by helper")
            compose = ["docker", "compose", "--project-name", production.PRODUCTION]
            with (
                patch.object(production, "run") as run,
                patch.object(production, "containers", return_value=[]),
                patch.object(production, "port_state", return_value=set()),
                redirect_stdout(io.StringIO()),
            ):
                production.restore(compose, env, rollback, (b"original", None), True, None)
            run.assert_called_once_with(
                [*compose, "down"], "Unable to remove the new production project.", timeout=90
            )
            self.assertEqual(env.read_bytes(), b"original")
            self.assertFalse(rollback.exists())

    def test_rejects_non_loopback_listener_before_mutation(self):
        with patch.object(production, "run", return_value=b"LISTEN 0 128 0.0.0.0:3152 0.0.0.0:*\n"):
            with self.assertRaisesRegex(production.DeploymentError, "loopback"):
                production.port_state(True)

    @unittest.skipUnless(shutil.which("openssl"), "OpenSSL is unavailable")
    def test_encrypted_handoff_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "key.pem"
            subprocess.run(
                ["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072",
                 "-out", str(key)], check=True, capture_output=True
            )
            public = subprocess.check_output(["openssl", "pkey", "-in", str(key), "-pubout"])
            token = "b" * 64
            encrypted = production.encrypt_token(base64.b64encode(public), token)
            self.assertNotIn(token, encrypted)
            clear = subprocess.run(
                ["openssl", "pkeyutl", "-decrypt", "-inkey", str(key),
                 "-pkeyopt", "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha256",
                 "-pkeyopt", "rsa_mgf1_md:sha256"],
                input=base64.b64decode(encrypted), check=True, capture_output=True
            ).stdout
            self.assertEqual(clear, token.encode())


if __name__ == "__main__":
    unittest.main()
