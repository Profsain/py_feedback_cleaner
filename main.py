import argparse
from src.feedback_cleaner import run_pipeline

def parse_args():
    parser = argparse.ArgumentParser(description="Customer Feedback Cleaner Utility")
    parser.add_argument("--input", "-i", default="data/feedback.json", help="Path to input JSON")
    parser.add_argument("--output", "-o", default="output/cleaned_feedback.json", help="Path to output JSON")
    return parser.parse_args()

def main():
    args = parse_args()
    summary = run_pipeline(args.input, args.output)
    print(f"Processed {summary['n_input']} messages. Saved cleaned output to: {summary['output_path']}")

if __name__ == "__main__":
    main()
