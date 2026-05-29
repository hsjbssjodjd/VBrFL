import pandas as pd

def detect_low_variance_stf(excel_path, threshold=0.02):
    df = pd.read_csv(excel_path)

    stf_cols = [c for c in df.columns if c.startswith("stf_")]

    low_info = []
    high_info = []

    print("\n=== STF Feature Variance Report ===\n")

    for col in stf_cols:
        mean = df[col].mean()
        var = df[col].var()

        info = {
            "feature": col,
            "mean": round(mean, 4),
            "variance": round(var, 6)
        }

        if mean < threshold or mean > 1 - threshold:
            low_info.append(info)
        else:
            high_info.append(info)

    print("❌ Low-information STF features (建议删除):")
    for x in low_info:
        print(x)

    print("\n✅ Informative STF features (建议保留):")
    for x in high_info:
        print(x)

    return low_info, high_info
    
if __name__ == "__main__":
    low, high = detect_low_variance_stf("stf_features.csv")
