import datetime
import hashlib
import hmac
import json
import os
import urllib.request
import urllib.error


SUBMISSION_URL = "https://b12.io/apply/submission"
SIGNING_SECRET = os.environ["B12_SIGNING_SECRET"]


def iso_timestamp() -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    return now.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def main() -> None:
    repository = os.environ["GITHUB_REPOSITORY"]
    run_id = os.environ["GITHUB_RUN_ID"]
    server_url = os.environ.get("GITHUB_SERVER_URL", "https://github.com")

    repository_link = f"{server_url}/{repository}"
    action_run_link = f"{repository_link}/actions/runs/{run_id}"

    payload = {
        "timestamp": iso_timestamp(),
        "name": "Hisham Panamthodi Kajahussain",
        "email": "hishampk.dev@gmail.com",
        "resume_link": "https://portfolio-pink-eta-46j8ciytqu.vercel.app",
        "repository_link": repository_link,
        "action_run_link": action_run_link,
    }

    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    digest = hmac.new(
        SIGNING_SECRET.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()

    request = urllib.request.Request(
        SUBMISSION_URL,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Signature-256": f"sha256={digest}",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response_body = response.read().decode("utf-8")
            result = json.loads(response_body)

            if result.get("success") is True:
                print(f"Receipt: {result.get('receipt')}")
            else:
                raise RuntimeError(f"Unexpected response: {response_body}")

    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8")
        raise RuntimeError(f"HTTP {error.code}: {error_body}") from error


if __name__ == "__main__":
    main()
