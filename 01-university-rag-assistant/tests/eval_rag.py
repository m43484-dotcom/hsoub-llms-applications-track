from src.rag_assistant import ask_assistant

EVAL_CASES = [
    {
        "question": "How do I postpone a test?",
        "expected_page": 4,
        "expected_keyword": "REG-402",
        "should_refuse": False,
    },
    {
        "question": "If I drop out in the third week, how much money do I get back?",
        "expected_page": 6,
        "expected_keyword": "75%",
        "should_refuse": False,
    },
    {
        "question": "What GPA do I need to make the Dean's List?",
        "expected_page": 4,
        "expected_keyword": "3.60",
        "should_refuse": False,
    },
    {
        "question": "Can I use ChatGPT for my homework?",
        "expected_page": 7,
        "expected_keyword": "Disclosure",
        "should_refuse": False,
    },
    {
        "question": "How much is the monthly student parking permit on campus?",
        "expected_page": None,
        "expected_keyword": "not have enough information",
        "should_refuse": True,
    },
]


def run_evaluation() -> None:
    passed = 0
    for idx, case in enumerate(EVAL_CASES, start=1):
        result = ask_assistant(case["question"])
        answer = result["answer"]
        pages = [s["page"] for s in result["sources"]]

        if case["should_refuse"]:
            ok = case["expected_keyword"].lower() in answer.lower()
        else:
            page_ok = case["expected_page"] in pages
            keyword_ok = case["expected_keyword"].lower() in answer.lower()
            ok = page_ok and keyword_ok

        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        print(f"[{status}] Case {idx}: {case['question']}")
        print(f"       Pages retrieved: {pages} | Expected: {case['expected_page']}")
        print(f"       Answer snippet: {answer[:140]}...\n")

    print(f"Evaluation Score: {passed}/{len(EVAL_CASES)} passed")


if __name__ == "__main__":
    run_evaluation()