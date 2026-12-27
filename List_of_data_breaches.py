import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


wikipedia_url = "https://en.wikipedia.org/wiki/List_of_data_breaches"

request_headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

print("Fetching Wikipedia page...")
response = requests.get(wikipedia_url, headers=request_headers)
html_content = response.text

print("Status code:", response.status_code)


soup = BeautifulSoup(html_content, "html.parser")
all_tables = soup.find_all("table", class_="wikitable")
print("Tables found:", len(all_tables))

company_table = None

for table in all_tables:
    first_row = table.find("tr")
    header_text = first_row.get_text()
    if "Entity" in header_text:
        company_table = table
        break

if company_table is None:
    print("Company table not found.")
else:
    print("Company table found. Extracting data")


def extract_number(text):
    number_characters = ""
    for character in text:
        if character.isdigit() or character == ",":
            number_characters = number_characters + character
        else:
            break

    number_characters = number_characters.replace(",", "")

    if number_characters == "":
        return None
    else:
        return int(number_characters)


data_list = []

if company_table is not None:
    all_rows = company_table.find_all("tr")
    data_rows = all_rows[1:]

    for row in data_rows:
        cells = row.find_all("td")

        if len(cells) >= 5:
            entity_name = cells[0].get_text(strip=True)
            year_text = cells[1].get_text(strip=True)
            records_text = cells[2].get_text(strip=True)
            organization_type = cells[3].get_text(strip=True)
            method = cells[4].get_text(strip=True)

            if len(data_list) < 5:
                print("Raw Records text found:", repr(records_text))

            records_number = extract_number(records_text)

            one_breach = {
                "Entity": entity_name,
                "Year": year_text,
                "Records": records_number,
                "Organization Type": organization_type,
                "Method": method,
            }

            data_list.append(one_breach)

print("Total rows extracted:", len(data_list))


data_breaches_df = pd.DataFrame(data_list)

output_csv_path = "data_breaches.csv"
data_breaches_df.to_csv(output_csv_path, index=False)
print("CSV file saved:", output_csv_path)

print("\n Part of the cleaned table:")
print(data_breaches_df.head(10))

missing_records_count = data_breaches_df["Records"].isnull().sum()
print("Number of rows with missing records:", missing_records_count)


method_counts = data_breaches_df["Method"].value_counts()
top_10_methods = method_counts.head(10)

plt.figure(figsize=(10, 6))
sns.barplot(
    x=top_10_methods.values,
    y=top_10_methods.index,
    hue=top_10_methods.index,
    palette="pastel",
    legend=False
)
plt.xlabel("Number of Breaches")
plt.ylabel("Method")
plt.title("Top 10 Most Common Data Breach Methods")
plt.tight_layout()

output_chart_path = "top_breach_methods.png"
plt.savefig(output_chart_path)
print("Chart saved:", output_chart_path)

plt.show()
print("\n Successfully done")