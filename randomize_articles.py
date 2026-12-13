"""Randomize all 444 article records using seed 42 and export a CSV."""

import csv
import random
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
INPUT_FILE = FOLDER / "list_relevant_ta_444.csv"
OUTPUT_FILE = FOLDER / "list_relevant_ta_444_randomized.csv"
SEED = 42


def randomize_articles(input_file=INPUT_FILE, output_file=OUTPUT_FILE):
    raw = input_file.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    else:
        for encoding in ("utf-8", "cp1252", "latin-1"):
            try:
                raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue

    with input_file.open("r", encoding=encoding, newline="") as file:
        sample = file.read(16384)
        file.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel

        rows = list(csv.reader(file, dialect, doublequote=True))

    if not rows:
        raise ValueError("The input CSV is empty.")

    header = rows[0]
    articles = rows[1:]

    if len(articles) != 444 or any(not row or not row[0].strip() for row in articles):
        raise ValueError(
            f"Expected 444 nonempty article records after the header; "
            f"found {len(articles)} records."
        )

    randomized_articles = articles.copy()
    random.Random(SEED).shuffle(randomized_articles)

    # Standard CSV quotation: embedded quotes are doubled, not escaped
    # with a separate escape character. Keep the detected delimiter.
    # Write to a temporary file before replacing the output.
    temporary_file = output_file.with_suffix(".csv.tmp")
    try:
        with temporary_file.open("w", encoding=encoding, newline="") as file:
            writer = csv.writer(
                file,
                delimiter=dialect.delimiter,
                quotechar=dialect.quotechar or '"',
                doublequote=True,
                quoting=csv.QUOTE_MINIMAL,
                lineterminator="\r\n",
            )
            writer.writerow(header)
            writer.writerows(randomized_articles)

        # Verify the exported records and their order before publishing.
        with temporary_file.open("r", encoding=encoding, newline="") as file:
            exported = list(csv.reader(
                file,
                delimiter=dialect.delimiter,
                quotechar=dialect.quotechar or '"',
                doublequote=True,
            ))
        if exported != [header] + randomized_articles:
            raise ValueError("Verification failed: exported fields differ from input.")

        temporary_file.replace(output_file)
    finally:
        if temporary_file.exists():
            temporary_file.unlink()

    print(f"Randomized {len(randomized_articles)} articles using seed {SEED}.")
    print(f"Verified that all article fields were retained.")
    print(f"New CSV file: {output_file}")
# Display the first five randomized articles
    print("\nFirst five randomized articles:")
    for article in randomized_articles[:5]:
        print(article)
    return randomized_articles


if __name__ == "__main__":
    randomized_articles = randomize_articles()
