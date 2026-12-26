import pandas as pd
from datafusion import SessionContext, col
from datafusion import functions as F
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 1. Create a DataFusion session
ctx = SessionContext()

# 2. Register the Amazon dataset
csv_path = Path(__file__).with_name("amazon.csv")
amazon = pd.read_csv(csv_path)

#Cleaning

#One, "ONE", ONE record has "|" in rating column, instead of NaN(wth)
amazon["rating"] = pd.to_numeric(amazon["rating"].replace("|", 0), errors="coerce")

#converting rating_count to numeric, as it is in string format
amazon["rating_count"] = pd.to_numeric(amazon["rating_count"], errors="coerce")

#prices are in string, converting them to numbers
for column in ["actual_price", "discounted_price"]:
    amazon[column] = pd.to_numeric(
        amazon[column].str.replace(r"[₹,]", "", regex=True),
        errors="coerce"
    )

#Adding discount percentage column(same column, as string, is alr present, need one as float for analysis)
amazon['calculated_discount_percentage'] = ((amazon['actual_price'] - amazon['discounted_price']) / amazon['actual_price']) * 100

#normal stuff from here
df = ctx.from_pandas(amazon, name="amazon")

# 3. Inspect the dataset
preview_query = """
SELECT
    product_name,
    category,
    discounted_price,
    actual_price,
    rating
FROM amazon
LIMIT 10
"""

print("\n--- DATASET PREVIEW ---")
ctx.sql(preview_query).show()

# 4. SQL queries for analysis
distribution_query = """
SELECT
    category,
    COUNT(*) AS product_count
FROM amazon
GROUP BY category
ORDER BY product_count DESC
LIMIT 10
"""

category_distribution = """
SELECT
    category,
    AVG(rating) as avg_rating,
    COUNT(*) as total_products
FROM amazon
GROUP BY category
ORDER BY avg_rating DESC
"""

highestdiscount_query = """
SELECT
    product_name,
    actual_price,
    discounted_price,
    calculated_discount_percentage
FROM amazon
ORDER BY calculated_discount_percentage DESC
LIMIT 20
"""

highest_rated_products_query = """
SELECT
    product_name,
    rating,
    rating_count
FROM amazon
WHERE rating_count > 100
ORDER BY rating DESC
LIMIT 10
"""

print("\n--- TOP 10 PRODUCT CATEGORIES ---")
ctx.sql(distribution_query).show()

print("\n--- CATEGORY DISTRIBUTION ---")
ctx.sql(category_distribution).show()
    
print("\n--- TOP 10 HIGHEST DISCOUNTED PRODUCTS ---")
ctx.sql(query = highestdiscount_query).show()

print("\n--- TOP 10 HIGHEST RATED PRODUCTS ---")
ctx.sql(query = highest_rated_products_query).show()

# # 5. Inspect the query plan
# print("\n--- QUERY PLAN ---")
# ctx.sql("EXPLAIN " + distribution_query).show()
