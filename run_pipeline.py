from src.pipeline import run_pipeline

if __name__ == "__main__":
    results = run_pipeline()
    print("Training rows:", results["train_rows"])
    print("Synthetic test rows:", results["test_rows"])
    print("\nRegression summary:")
    print(results["model_summary"].to_string(index=False))
    print("\nThresholds:")
    print(results["thresholds"].to_string(index=False))
    print("\nDetected events:")
    if results["events"].empty:
        print("No events detected.")
    else:
        print(results["events"].to_string(index=False))
