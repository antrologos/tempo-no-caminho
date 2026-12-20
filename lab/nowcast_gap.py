"""Check the next eligible 15-minute forecast before requesting a backup job."""
from datetime import datetime, timezone
import os
import subprocess


def due(now, present):
    # Allow one minute for startup and the same one-minute margin as the issuer.
    quarter = 15*60
    target = (int(now.timestamp()+120)//quarter + 1)*quarter
    if present(target) is not False:
        return False
    return target-now.timestamp() <= 7*60 or present(target-quarter) is False


def exists(stamp):
    repo = os.environ["GITHUB_REPOSITORY"]
    key = datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m/%Y-%m-%dT%H%M.json.gz")
    path = f"repos/{repo}/contents/experiments/imediato-v1/issues/{key}?ref=lab-imediato"
    try:
        result = subprocess.run(["gh", "api", "--method", "HEAD", "--include", path],
                                capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    # Fail closed on rate limits, access errors, API outages or ambiguous output.
    status = result.stdout.partition("\n")[0].split()
    if len(status) < 2 or not status[0].startswith("HTTP/"):
        return None
    return {"200": True, "404": False}.get(status[1])


if __name__ == "__main__":
    if due(datetime.now(timezone.utc), exists):
        print("recuperar=true")
