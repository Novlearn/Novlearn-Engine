"""VPS transaction used only by the manual Engine production workflow."""

import base64
import hashlib
import json
import os
import re
import secrets
import stat
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


BASE = Path("/opt/novlearn-engine")
PRODUCTION = "novlearn-engine-production"
STAGING = "novlearn-engine-staging"
HELPER = Path("/usr/local/sbin/novlearn-engine-deploy")
ARCHIVE_HEADER = "x-engine-archive-sha256"
IMAGE = re.compile(r"ghcr\.io/novlearn/novlearn-engine-host@sha256:[a-f0-9]{64}")
SHA = re.compile(r"[a-f0-9]{64}")


class DeploymentError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise DeploymentError(message)


def run(args, failure, *, data=None, timeout=30):
    try:
        result = subprocess.run(
            args, input=data, capture_output=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        raise DeploymentError(failure) from None
    require(result.returncode == 0, failure)
    return result.stdout


def trusted_file(path, *, private=False):
    info = path.lstat()
    mask = 0o077 if private else 0o022
    require(
        stat.S_ISREG(info.st_mode) and info.st_uid == 0 and not info.st_mode & mask,
        "Unsafe ownership or permissions on an Engine configuration file.",
    )
    return path.read_bytes()


def snapshot(path):
    if not path.exists() and not path.is_symlink():
        return None
    return trusted_file(path, private=True)


def replace(path, data):
    if data is None:
        path.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(data)
            file.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def settings(data):
    require(data is not None, "Missing Engine environment file.")
    pairs = [line.partition("=") for line in data.decode().splitlines() if line]
    names = {"ENGINE_IMAGE", "HOST_PORT", "ENGINE_API_TOKEN"}
    require(
        len(pairs) == len(names)
        and {key for key, sep, _ in pairs if sep} == names,
        "Unexpected Engine environment file format.",
    )
    return {key: value for key, _, value in pairs}


def containers(project):
    ids = run(
        ["docker", "ps", "-aq", "--filter", f"label=com.docker.compose.project={project}"],
        "Unable to list the Engine Compose project.",
    ).decode().split()
    if not ids:
        return []
    return json.loads(run(["docker", "inspect", *ids], "Unable to inspect Engine."))


def service(containers_found, port):
    require(len(containers_found) == 1, "Expected exactly one Engine container.")
    container = containers_found[0]
    config = container["Config"]
    require(
        config["Labels"].get("com.docker.compose.service") == "engine"
        and container["State"]["Running"]
        and container["NetworkSettings"]["Ports"] == {
            "8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": str(port)}]
        },
        "Engine must be running with a single loopback port publication.",
    )
    return container


def port_state(expect_engine):
    listeners = run(["ss", "-H", "-ltn", "sport = :3152"], "Cannot inspect port 3152.")
    require(
        all(
            expect_engine and line.split()[3] == b"127.0.0.1:3152"
            for line in listeners.splitlines()
        ),
        "Port 3152 is already occupied or is not bound exclusively to loopback.",
    )
    publishers = run(
        ["docker", "ps", "--format", "{{.ID}}|{{.Ports}}"],
        "Cannot inspect Docker port publications.",
    )
    return {
        line.split(b"|", 1)[0].decode()
        for line in publishers.splitlines()
        if b":3152->" in line
    }


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = build_opener(ProxyHandler({}), NoRedirect())


def http(port, path, payload=None, token=None, archive=None):
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    if token is not None:
        headers["Authorization"] = "Bearer " + token
    if archive is not None:
        headers[ARCHIVE_HEADER] = archive
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(f"http://127.0.0.1:{port}{path}", data=data, headers=headers)
    try:
        response = OPENER.open(request, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.headers.get(ARCHIVE_HEADER), json.load(response)


def probe(port, token, archive, fixture):
    status, _, health = http(port, "/healthz")
    require(status == 200 and health.get("status") == "ok", f"Health failed on {port}.")
    instance_id = "production-smoke-" + uuid.uuid4().hex

    def execute(operation, payload):
        request = {
            "protocolVersion": 1,
            "requestId": uuid.uuid4().hex,
            "operation": operation,
            "payload": payload,
        }
        status, identity, body = http(port, "/run", request, token, archive)
        require(
            status == 200 and identity == archive and body.get("ok") is True
            and body.get("requestId") == request["requestId"],
            f"Authenticated {operation} failed on {port}.",
        )
        return body["value"], request

    instance, _ = execute(
        "instantiateExercise", {"definition": fixture, "seed": 42, "instanceId": instance_id}
    )
    require(instance.get("ok") is True, f"Could not instantiate exercise on {port}.")
    result, request = execute("gradeAnswer", {
        "official": instance["value"],
        "submission": {
            "schemaVersion": 5, "instanceId": instance_id, "questionId": "q",
            "answer": {"format": "latex", "source": "4"},
        },
    })
    require(result.get("state") == "correct", f"Synthetic answer was not correct on {port}.")
    print(f"PORT {port}: GET /healthz=200; authenticated grade=200 correct; archive={archive}", flush=True)
    if port == 3152:
        status, _, body = http(port, "/run", request, archive=archive)
        require(status == 401 and body.get("error") == "unauthorized", "Missing token was not rejected.")
        wrong = "1" * 64 if archive == "0" * 64 else "0" * 64
        status, _, body = http(port, "/run", request, token, wrong)
        require(status == 409 and body.get("error") == "archive-mismatch", "Wrong archive was not rejected.")
        print("PORT 3152: without token=401; wrong archive=409", flush=True)


def staging_state(fixture, expected_image=None, expected_archive=None):
    stage = service(containers(STAGING), 3151)
    config = stage["Config"]
    runtime = dict(value.split("=", 1) for value in config["Env"] if "=" in value)
    # Read the runtime identity without logging the environment or the token.
    archive = runtime.get("ENGINE_ARTIFACT_SHA256", "")
    token = settings(snapshot(BASE / "staging" / ".env"))["ENGINE_API_TOKEN"]
    require(SHA.fullmatch(archive), "Staging archive identity is missing.")
    if expected_image is not None:
        require(
            config["Image"] == expected_image and archive == expected_archive,
            "Live staging is not running the release requested for promotion.",
        )
    probe(3151, token, archive, fixture)
    return stage["Id"], stage["State"]["StartedAt"], config["Image"], archive


def production_container(image):
    production = service(containers(PRODUCTION), 3152)
    config, host = production["Config"], production["HostConfig"]
    require(config["Image"] == image, "Unexpected production image digest.")
    require(
        config["User"] == "1000:1000" and host["ReadonlyRootfs"] and host["Init"]
        and host["Memory"] == 384 * 1024 * 1024 and host["MemorySwap"] == host["Memory"]
        and host["PidsLimit"] == 64 and host["NanoCpus"] == 1_500_000_000
        and "ALL" in (host["CapDrop"] or []) and not host["Privileged"]
        and "no-new-privileges:true" in (host["SecurityOpt"] or []),
        "Production container isolation limits do not match.",
    )
    cid = production["Id"]
    require(port_state(True) == {cid[:12]}, "Unexpected Docker publication of port 3152.")
    return production


def effective_swap(cid):
    swap = run(
        ["docker", "exec", cid, "cat", "/sys/fs/cgroup/memory.swap.max"],
        "Not able to verify effective production swap limit.",
    )
    return swap.strip()


def qualify_production(image, archive, token, fixture):
    production = production_container(image)
    require(effective_swap(production["Id"]) == b"0", "Effective production swap limit is not zero.")
    probe(3152, token, archive, fixture)
    print(f"PRODUCTION_IMAGE={image}; bind=127.0.0.1:3152", flush=True)


def repair_production_swap(image, archive, compose_hash, encoded_fixture):
    require(IMAGE.fullmatch(image) and SHA.fullmatch(archive), "Invalid release identity.")
    require(
        hashlib.sha256(trusted_file(BASE / "compose.yml")).hexdigest() == compose_hash,
        "Installed Compose differs from the reviewed file; no services changed.",
    )
    fixture = json.loads(base64.b64decode(encoded_fixture, validate=True))
    config = settings(snapshot(BASE / "production" / ".env"))
    token = config["ENGINE_API_TOKEN"]
    require(config["ENGINE_IMAGE"] == image and config["HOST_PORT"] == "3152" and SHA.fullmatch(token),
            "Production configuration does not match the reviewed release.")

    before = production_container(image)
    cid = before["Id"]
    runtime = set(before["Config"]["Env"])
    require(f"ENGINE_ARTIFACT_SHA256={archive}" in runtime and f"ENGINE_API_TOKEN={token}" in runtime,
            "Running production archive or token does not match; no services changed.")
    changed = effective_swap(cid) != b"0"
    if changed:
        require(run(["docker", "info", "--format", "{{json .SwapLimit}}"],
                    "Could not read Docker swap support.").strip() == b"true",
                "Docker does not support enforcing swap limits.")
        run(["docker", "update", "--memory", "402653184", "--memory-swap", "402653184", cid],
            "Could not reapply the production container limits.")

    after = production_container(image)
    require(after["Id"] == cid and after["Image"] == before["Image"]
            and after["State"]["Pid"] == before["State"]["Pid"]
            and after["Config"]["Env"] == before["Config"]["Env"],
            "Production container identity changed during the operation.")
    require(effective_swap(cid) == b"0", "Effective production swap limit is not zero after update.")
    print(f"PRODUCTION_SWAP_REPAIR: applied={str(changed).lower()}; swap=0; same_process=true", flush=True)
    probe(3152, token, archive, fixture)


def encrypt_token(recipient, token):
    with tempfile.TemporaryDirectory() as directory:
        public_key = Path(directory) / "recipient.pem"
        public_key.write_bytes(base64.b64decode(recipient, validate=True))
        result = subprocess.run(
            ["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", str(public_key),
             "-pkeyopt", "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha256",
             "-pkeyopt", "rsa_mgf1_md:sha256"],
            input=token.encode(), capture_output=True, timeout=10, check=False,
        )
    require(result.returncode == 0 and len(result.stdout) >= 384, "Recipient must supply a valid RSA public key of at least 3072 bits.")
    return base64.b64encode(result.stdout).decode("ascii")


def deploy_image(helper, image, credentials):
    phases = {"lock", "registry-login", "environment", "image-pull", "compose-up", "healthcheck"}
    try:
        result = subprocess.run(
            [str(helper), "production", image], input=credentials,
            capture_output=True, timeout=420, check=False,
        )
    except PermissionError:
        raise DeploymentError("Production helper cannot execute from its private directory.") from None
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DeploymentError(f"Production helper could not complete ({type(error).__name__}).") from None
    if result.returncode:
        markers = [line.partition(b"=")[2].decode("ascii", "replace")
                   for line in result.stdout.splitlines()
                   if line.startswith(b"ENGINE_DEPLOY_PHASE=")]
        phase = next((marker for marker in reversed(markers) if marker in phases), "startup")
        raise DeploymentError(f"Production helper failed at {phase} (exit {result.returncode}).")


def restore(compose, env, rollback, original, first, before):
    if first:
        if env.exists():
            run([*compose, "down"], "Unable to remove the new production project.", timeout=90)
        require(not containers(PRODUCTION) and not port_state(False), "Production port was not restored.")
    replace(env, original[0])
    replace(rollback, original[1])
    if not first:
        run(
            [*compose, "up", "-d", "--no-build", "--pull", "never"],
            "Unable to restore the previous production image.", timeout=90,
        )
        require(
            service(containers(PRODUCTION), 3152)["Config"]["Image"] == before,
            "Previous production image could not be verified.",
        )
        for _ in range(15):
            try:
                status, _, health = http(3152, "/healthz")
                if status == 200 and health.get("status") == "ok":
                    break
            except (OSError, ValueError):
                pass
            time.sleep(2)
        else:
            raise DeploymentError("Previous production image did not become healthy.")
    print("PRODUCTION_RESTORED", flush=True)


def deploy(operation, image, archive, compose_hash, encoded_fixture, recipient, encoded_helper):
    require(operation in ("promote", "rollback") and IMAGE.fullmatch(image)
            and SHA.fullmatch(archive), "Invalid release arguments.")
    require(os.geteuid() == 0, "Production preflight requires approved root access.")
    fixture = json.loads(base64.b64decode(encoded_fixture, validate=True))
    installed = trusted_file(HELPER)
    reviewed = base64.b64decode(encoded_helper, validate=True)
    require(
        bool(installed) and os.access(HELPER, os.X_OK) and reviewed.startswith(b"#!/usr/bin/env bash\n"),
        "Production deployment helper must be installed and executable.",
    )
    require(
        hashlib.sha256(trusted_file(BASE / "compose.yml")).hexdigest() == compose_hash,
        "Installed Compose differs from the reviewed file; no services changed.",
    )
    require(
        trusted_file(Path("/etc/novlearn-engine-owner")).strip() == b"novlearn",
        "Unexpected Engine registry owner.",
    )
    folder = BASE / "production"
    create_directory = not folder.exists() and not folder.is_symlink()
    for path in (BASE, folder) if not create_directory else (BASE,):
        info = path.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022,
                "Unsafe Engine production directory.")
    env, rollback = folder / ".env", folder / ".env.rollback"
    original = snapshot(env), snapshot(rollback)
    current = containers(PRODUCTION)
    first = not current
    before = None
    publishers = port_state(not first)
    if first:
        require(not publishers, "Another Docker project has reserved 3152.")
        require(operation == "promote", "First deployment must be a promotion.")
        require(bool(recipient), "Set ENGINE_TOKEN_RECIPIENT_PUBLIC_KEY before first deployment.")
    else:
        existing = service(current, 3152)
        before = existing["Config"]["Image"]
        existing_env = settings(original[0])
        require(publishers == {existing["Id"][:12]} and existing_env["HOST_PORT"] == "3152"
                and IMAGE.fullmatch(before) and existing_env["ENGINE_IMAGE"] == before,
                "Existing production configuration cannot be restored safely.")
    print(f"PRODUCTION_PREFLIGHT: helper installed and authorized; port {'free' if first else 'owned by production'}", flush=True)

    baseline = staging_state(fixture, image if operation == "promote" else None, archive)
    stage_token = settings(snapshot(BASE / "staging" / ".env"))["ENGINE_API_TOKEN"]
    token = secrets.token_hex(32) if first else existing_env["ENGINE_API_TOKEN"]
    require(SHA.fullmatch(token) and not secrets.compare_digest(token, stage_token),
            "Production token must contain 32 bytes and differ from staging.")
    encrypted = encrypt_token(recipient, token) if recipient else None
    registry = sys.stdin.buffer.read(8192)
    require(
        re.fullmatch(rb"[A-Za-z0-9-]{1,39}\n[^\s]{32,4096}\n", registry),
        "Registry credentials were not passed correctly.",
    )
    compose = ["docker", "compose", "--project-name", PRODUCTION, "--env-file", str(env),
               "-f", str(BASE / "compose.yml")]

    if create_directory:
        folder.mkdir(mode=0o700)
    try:
        if first:
            placeholder = "ghcr.io/novlearn/novlearn-engine-host@sha256:" + "0" * 64
            replace(env, f"ENGINE_IMAGE={placeholder}\nHOST_PORT=3152\nENGINE_API_TOKEN={token}\n".encode())
        with tempfile.TemporaryDirectory(dir=folder, prefix=".helper-") as directory:
            helper = HELPER
            if installed != reviewed:
                # The original shared helper may still reject modern GHCR tokens.
                # Use a private, production-only copy without updating the installed helper.
                helper = Path(directory) / "novlearn-engine-deploy-production"
                helper.write_bytes(reviewed)
                helper.chmod(0o700)
                print("Using the reviewed transient production-only helper.", flush=True)
            deploy_image(helper, image, registry)
        qualify_production(image, archive, token, fixture)
        require(staging_state(fixture) == baseline, "Staging changed during the production workflow.")
    except Exception:
        restore(compose, env, rollback, original, first, before)
        if create_directory:
            folder.rmdir()
        require(staging_state(fixture) == baseline, "Production restored, but staging differs from preflight.")
        raise
    if encrypted:
        print(f"ENGINE_TOKEN_RSA_OAEP={encrypted}", flush=True)


if __name__ == "__main__":
    import fcntl

    os.umask(0o077)
    try:
        with open("/run/lock/novlearn-engine-production-workflow.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if sys.argv[1:2] == ["repair-swap"]:
                with open("/run/lock/novlearn-engine-production.lock", "a") as helper_lock:
                    fcntl.flock(helper_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    repair_production_swap(*sys.argv[2:])
            else:
                deploy(*sys.argv[1:])
    except DeploymentError as error:
        sys.exit(str(error))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        # Never print exception details: they may contain request/env data.
        sys.exit(f"Production workflow failed ({type(error).__name__}).")
