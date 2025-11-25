import pandas as pd
import matplotlib.pyplot as plt
import openpyxl
# Load Excel file
df = pd.read_excel(r"C:\Users\Marhaba\Desktop\port data.xlsx")
print(df.columns)
# Remove duplicates
df = df.drop_duplicates()
# Handle missing CustomerID and Description
df = df.dropna(subset=['CustomerID', 'Description'])
# Filter invalid data (negative quantities or prices)
df = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0)]
# Convert InvoiceDate to datetime
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')
# Remove rows where InvoiceDate became NaT
df = df.dropna(subset=['InvoiceDate'])
# Calculate TotalPrice
df['TotalPrice'] = df['Quantity'] * df['UnitPrice']
# Extract Month-Year for trends
df['MonthYear'] = df['InvoiceDate'].dt.to_period('M')
# Top-selling products
top_products = df.groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(10)
# Monthly sales
monthly_sales = df.groupby('MonthYear')['TotalPrice'].sum()
# Reference date
reference_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
# Calculate RFM metrics
rfm = df.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (reference_date - x.max()).days,  # Recency
    'InvoiceNo': 'count',  # Frequency
    'TotalPrice': 'sum'     # Monetary
})
# Rename columns correctly
rfm.rename(columns={
    'InvoiceDate': 'Recency',
    'InvoiceNo': 'Frequency',
    'TotalPrice': 'Monetary'
}, inplace=True)
# Quantiles for segmentation
quantiles = rfm['Monetary'].quantile([0.33, 0.66])
# Customer segmentation
rfm['Segment'] = 'Low-Value'
rfm.loc[rfm['Monetary'] > quantiles.loc[0.33], 'Segment'] = 'Medium-Value'
rfm.loc[rfm['Monetary'] > quantiles.loc[0.66], 'Segment'] = 'High-Value'
# Top 10 Products
plt.figure(figsize=(10, 6))
top_products.plot(kind='bar')
plt.title('Top 10 Selling Products')
plt.xlabel('Product Description')
plt.ylabel('Total Quantity Sold')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()
# Monthly Sales Trends
plt.figure(figsize=(10, 6))
monthly_sales.plot(kind='line', marker='o')
plt.title('Monthly Sales Trends')
plt.xlabel('Month-Year')
plt.ylabel('Total Sales ($)')
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.show()
# Pie Chart(Customer Segments)
segment_counts = rfm['Segment'].value_counts()
plt.figure(figsize=(8, 8))
plt.pie(segment_counts, labels=segment_counts.index, autopct='%1.1f%%')
plt.title('Customer Segmentation')
plt.show()
print("Top 10 Selling Products:")
print(top_products)
print("\nCustomer Segment Counts:")
print(segment_counts)
