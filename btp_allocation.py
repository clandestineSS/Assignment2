import pandas as pd

def allocate_students(input_file, output_file="output_btp_mtp_allocation.csv"):
    try:
        df = pd.read_csv(input_file)
        # Get faculty list dynamically (all columns after CGPA)
        faculty_list = list(df.columns[4:])
        n = len(faculty_list)

        # Sort by CGPA descending
        df = df.sort_values(by="CGPA", ascending=False).reset_index(drop=True)

        # Track allocations
        allocations = []

        # Unassigned student indices
        unassigned = list(df.index)

        # Cycle-wise allocation
        cycle = 1
        while unassigned:
            used_faculties = set()  # faculties taken in this cycle
            new_unassigned = []

            for idx in unassigned:
                # Skip if all faculties full this cycle
                if len(used_faculties) == n:
                    new_unassigned.append(idx)
                    continue

                # Get this student's preferences sorted by rank (ascending)
                student = df.loc[idx]
                prefs = student[faculty_list].sort_values().index.tolist()

                # Try to find the first available faculty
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

            # Prepare next cycle
            unassigned = new_unassigned
            cycle += 1

        # Save output CSV
        output_df = pd.DataFrame(allocations)
        output_df.to_csv(output_file, index=False)
        print(f"✅ Allocation completed successfully. Saved to {output_file}")

        return output_df

    except Exception as e:
        print(f"❌ Error during allocation: {e}")


if __name__ == "__main__":
    input_path = "input_btp_mtp_allocation.csv"
    output_path = "output_btp_mtp_allocation.csv"
    allocate_students(input_path, output_path)
