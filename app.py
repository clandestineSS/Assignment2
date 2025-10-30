import streamlit as st
import pandas as pd
import io
import logging

# ------------------------
# Configure logger
# ------------------------
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# ------------------------
# Allocation Function
# ------------------------
def allocate_students(df):
    try:
        faculty_list = list(df.columns[4:])
        n = len(faculty_list)
        df = df.sort_values(by="CGPA", ascending=False).reset_index(drop=True)

        allocations = []
        unassigned = list(df.index)
        cycle = 1

        while unassigned:
            used_faculties = set()
            new_unassigned = []

            for idx in unassigned:
                if len(used_faculties) == n:
                    new_unassigned.append(idx)
                    continue

                student = df.loc[idx]
                prefs = student[faculty_list].sort_values().index.tolist()
                assigned = False

                for fac in prefs:
                    if fac not in used_faculties:
                        allocations.append({
                            "Roll": student["Roll"],
                            "Name": student["Name"],
                            "Email": student["Email"],
                            "CGPA": student["CGPA"],
                            "Faculty_Assigned": fac,
                            "Cycle": cycle
                        })
                        used_faculties.add(fac)
                        assigned = True
                        break

                if not assigned:
                    new_unassigned.append(idx)

            unassigned = new_unassigned
            cycle += 1

        return pd.DataFrame(allocations)

    except Exception as e:
        logging.error(f"Allocation error: {e}")
        st.error(f"❌ Allocation error: {e}")
        return None

# ------------------------
# Faculty Preference Count Function
# ------------------------
def generate_fac_pref_count(df):
    try:
        faculty_cols = df.columns.tolist()[4:]
        preference_ranks = sorted(pd.unique(df[faculty_cols].values.ravel()))
        preference_ranks = [int(r) for r in preference_ranks if not pd.isna(r)]

        fac_pref_counts = pd.DataFrame({'Faculty': faculty_cols})

        for rank in preference_ranks:
            counts = (df[faculty_cols] == rank).sum().reset_index()
            counts.columns = ['Faculty', f'Pref{rank}_Count']
            fac_pref_counts = fac_pref_counts.merge(counts, on='Faculty', how='left')

        fac_pref_counts = fac_pref_counts.fillna(0).astype(
            {col: int for col in fac_pref_counts.columns if col != 'Faculty'}
        )

        return fac_pref_counts

    except Exception as e:
        logging.error(f"Preference count error: {e}")
        st.error(f"❌ Preference count error: {e}")
        return None

# ------------------------
# Streamlit UI
# ------------------------
st.title("🎓 BTP/MTP Allocation System")
st.write("Upload your student preference CSV to generate allocations and faculty preference stats.")

uploaded_file = st.file_uploader("📤 Upload Input CSV File", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.success("✅ File uploaded successfully!")
        st.dataframe(df.head(10), use_container_width=True)

        if st.button("🚀 Run Allocation"):
            st.info("Running allocation process...")

            alloc_df = allocate_students(df)
            fac_df = generate_fac_pref_count(df)

            if alloc_df is not None and fac_df is not None:
                st.success("✅ Both outputs generated successfully!")

                # 🔹 Allocation Results (show all rows)
                st.subheader("📋 Allocation Results (All Students)")
                st.dataframe(alloc_df, use_container_width=True, height=600)

                # 🔹 Faculty Preference Count (show all)
                st.subheader("🏫 Faculty Preference Count (All Faculties)")
                st.dataframe(fac_df, use_container_width=True, height=400)

                # 🔹 Download Buttons
                alloc_csv = io.BytesIO()
                fac_csv = io.BytesIO()
                alloc_df.to_csv(alloc_csv, index=False)
                fac_df.to_csv(fac_csv, index=False)

                st.download_button(
                    label="⬇️ Download Allocation CSV",
                    data=alloc_csv.getvalue(),
                    file_name="output_btp_mtp_allocation.csv",
                    mime="text/csv"
                )

                st.download_button(
                    label="⬇️ Download Faculty Preference Count CSV",
                    data=fac_csv.getvalue(),
                    file_name="fac_preference_count.csv",
                    mime="text/csv"
                )

    except Exception as e:
        st.error(f"❌ Error reading file: {e}")
        logging.error(f"Error reading input: {e}")
