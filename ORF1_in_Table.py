import argparse
import pandas as pd


def add_polymerase_type(table1_path, table2_path, output_path):
    # Table-1: BLAST-like table
    table1 = pd.read_csv(table1_path, sep=None, engine="python")

    # Table-2: Excel annotation table
    table2 = pd.read_excel(table2_path)

    required_table1 = "reference_id"
    required_table2 = ["reference_id", "polymerase type"]

    if required_table1 not in table1.columns:
        raise ValueError(f"Table-1 must contain column: {required_table1}")

    for col in required_table2:
        if col not in table2.columns:
            raise ValueError(f"Table-2 must contain column: {col}")

    # Keep only the mapping columns from Table-2
    polymerase_map = table2[["reference_id", "polymerase type"]].drop_duplicates()

    # Merge polymerase type into Table-1
    output = table1.merge(
        polymerase_map,
        on="reference_id",
        how="left"
    )

    # Rename all columns except query_id by appending _ORF1
    output = output.rename(
        columns={
            col: f"{col}_ORF1"
            for col in output.columns
            if col != "query_id"
        }
    )

    # Save output
    if output_path.endswith(".xlsx"):
        output.to_excel(output_path, index=False)
    else:
        output.to_csv(output_path, sep="\t", index=False)

    return output


def main():
    parser = argparse.ArgumentParser(
        description="Add polymerase type from Table-2 to Table-1 using reference_id."
    )

    parser.add_argument(
        "--table1",
        required=True,
        help="Input Table-1 file, e.g. closest_ref_ORF1.tsv"
    )

    parser.add_argument(
        "--table2",
        required=True,
        help="Input Table-2 Excel file containing reference_id and polymerase type"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output modified Table-1, e.g. Table-1_with_polymerase_ORF1.tsv"
    )

    args = parser.parse_args()

    add_polymerase_type(
        table1_path=args.table1,
        table2_path=args.table2,
        output_path=args.output
    )


if __name__ == "__main__":
    main()