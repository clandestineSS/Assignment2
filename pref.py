import pandas as pd
import logging

# Configure logger
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

try:
    # Load input data
    input_file = "input_btp_mtp_allocation.csv"
    df = pd.read_csv(input_file)
    logging.info("Input file loaded successfully.")

    # Identify faculty columns dynamically (after CGPA)
    faculty_cols = df.columns.tolist()[4:]  # Columns after CGPA
    logging.info(f"Faculty columns identified: {faculty_cols}")

    # Get all possible preference ranks (e.g. 1..18)
    preference_ranks = sorted(pd.unique(df[faculty_cols].values.ravel()))
    preference_ranks = [int(r) for r in preference_ranks if not pd.isna(r)]
    logging.info(f"Preference ranks found: {preference_ranks}")

    # Create an empty dataframe for results
    fac_pref_counts = pd.DataFrame({'Faculty': faculty_cols})

    # Count how many times each rank appears per faculty
    for rank in preference_ranks:
        counts = (df[faculty_cols] == rank).sum().reset_index()
        counts.columns = ['Faculty', f'Pref{rank}_Count']
        fac_pref_counts = fac_pref_counts.merge(counts, on='Faculty', how='left')

    # Fill NaN with 0 and ensure integers
    fac_pref_counts = fac_pref_counts.fillna(0).astype({col: int for col in fac_pref_counts.columns if col != 'Faculty'})

    # Save to CSV
    output_file = "fac_preference_count.csv"
    fac_pref_counts.to_csv(output_file, index=False)
    logging.info(f"Faculty preference count file saved as {output_file}")

    print("✅ fac_preference_count.csv generated successfully!")

except Exception as e:
    logging.error(f"Error generating faculty preference count: {e}")
    print("❌ An error occurred. Check app.log for details.")
