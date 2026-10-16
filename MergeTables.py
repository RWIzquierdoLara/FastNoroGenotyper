import argparse
import pandas as pd


def merge_tables(table1_path, table2_path, output_path):
    # Read input tables
    df1 = pd.read_csv(table1_path, sep="\t")
    df2 = pd.read_csv(table2_path, sep="\t")

    # Verify query_id exists
    if "query_id" not in df1.columns:
        raise ValueError(f"'query_id' not found in {table1_path}")

    if "query_id" not in df2.columns:
        raise ValueError(f"'query_id' not found in {table2_path}")

    # Full outer join to retain all rows from both tables
    merged = pd.merge(
        df1,
        df2,
        on="query_id",
        how="outer"
    )

    # Save result
    if output_path.endswith(".xlsx"):
        merged.to_excel(output_path, index=False)
    else:
        merged.to_csv(output_path, sep="\t", index=False)

    print(f"Merged table written to: {output_path}")
    print(f"Rows: {len(merged)}")
    print(f"Columns: {len(merged.columns)}")

    return merged


def main():
    parser = argparse.ArgumentParser(
        description="Merge two tables using query_id while retaining all rows."
    )

    parser.add_argument(
        "--table1",
        required=True,
        help="First table (e.g. closest_ref_ORF1_a.tsv)"
    )

    parser.add_argument(
        "--table2",
        required=True,
        help="Second table (e.g. closest_ref_ORF2_a.tsv)"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output merged table (.tsv or .xlsx)"
    )

    args = parser.parse_args()

    merge_tables(
        args.table1,
        args.table2,
        args.output
    )


if __name__ == "__main__":
    main()