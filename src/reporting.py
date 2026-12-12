import csv
import io

def build_csv_report(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Timestamp", "People", "Density", "Risk level", "Risk score"])
    writer.writerows(rows)
    return output.getvalue()
