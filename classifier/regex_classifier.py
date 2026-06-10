import re

# --- Pattern Dictionary ---
# Each category has a list of regex patterns.
# Order matters: more specific patterns should come first.

PATTERNS = {
    "Security Alert": [
        r"multiple login failures",
        r"login attempt.{0,20}fail",
        r"unauthorized access",
        r"security breach",
        r"suspicious.{0,20}activit",
        r"brute.?force",
        r"invalid (credentials|token|api.?key)",
        r"access denied",
        r"permission denied",
    ],
    "Resource Usage": [
        r"(memory|mem|ram).{0,30}\d+\s*(mb|gb|kb)",
        r"phys.?mem",
        r"cpu.{0,20}\d+(\.\d+)?\s*%",
        r"disk.{0,20}\d+\s*(mb|gb|tb)",
        r"heap (usage|size)",
        r"out of memory",
        r"high (memory|cpu|disk)",
        r"\d+\s*(mb|gb).{0,20}(used|allocated|consumed)",
    ],
    "Workflow Error": [
        r"could not complete",
        r"invalid priority",
        r"undefined escalation",
        r"task assignment.{0,30}(fail|error|invalid)",
        r"workflow.{0,20}(fail|error|stuck|blocked)",
        r"escalation.{0,20}(fail|error|level)",
        r"queue.{0,20}(full|overflow|blocked)",
        r"job.{0,20}(fail|error|abort)",
    ],
    "Bug/Exception": [
        r"exception",
        r"traceback",
        r"null.?pointer",
        r"index.?out.?of.?(range|bounds)",
        r"stack.?overflow",
        r"segmentation.?fault",
        r"unhandled.{0,10}error",
        r"runtime.?error",
        r"syntax.?error",
        r"\berror\b.{0,30}line \d+",
    ],
    "General Info": [
        r"server started",
        r"service (started|stopped|restarted)",
        r"connection (established|closed|opened)",
        r"request (received|processed|completed)",
        r"user.{0,20}(logged in|logged out|created|updated)",
        r"database (connected|disconnected)",
        r"config.{0,10}(loaded|updated|applied|reloaded)",
        r"backup (started|completed|failed)",
    ],
}


def classify_with_regex(log: str) -> dict:
    """
    Try to classify a log message using regex patterns.

    Returns:
        dict with keys:
            - 'label': matched category or 'Unknown'
            - 'matched_pattern': the pattern that matched, or None
            - 'confidence': 'high' (regex match) or None (unknown)
    """
    log_lower = log.lower().strip()

    for label, patterns in PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, log_lower):
                return {
                    "label": label,
                    "matched_pattern": pattern,
                    "confidence": "high",
                    "method": "regex",
                }

    return {
        "label": "Unknown",
        "matched_pattern": None,
        "confidence": None,
        "method": "regex",
    }


# --- Quick test when run directly ---
if __name__ == "__main__":
    test_logs = [
        "Multiple login failures encountered on user 9852 account",
        "Abnormal system behavior on server 40, potential security breach",
        "[balance inflat] total memory: 8477 MB used: 512.90 MB phys_mem=84172MB",
        "Escalation rule execution failed for ticket ID 8867 - undefined escalation level",
        "Task assignment for TeamID 3420 could not complete due to invalid priority level",
        "NullPointerException at line 204 in UserService.java",
        "Server started successfully on port 8080",
        "This is a totally random log message that matches nothing",
    ]

    print("=" * 60)
    print("REGEX CLASSIFIER — TEST RUN")
    print("=" * 60)
    for log in test_logs:
        result = classify_with_regex(log)
        status = "✅" if result["label"] != "Unknown" else "❓"
        print(f"\n{status} Log: {log[:60]}...")
        print(f"   Label   : {result['label']}")
        if result["matched_pattern"]:
            print(f"   Pattern : {result['matched_pattern']}")
