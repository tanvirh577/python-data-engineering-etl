csv_content = """order_id,customer_name,city,product,price,quantity,order_date
1001,  rahim uddin ,Dhaka,Laptop,"75,000",1,2026-11-01
1002,Karim Hasan,chittagong,Mouse,1200,2,01/11/2026
1002,Karim Hasan,chittagong,Mouse,1200,2,01/11/2026
1003,Nusrat Jahan,,Keyboard,2500,,2026.11.03
1004,  TANVIR AHMED,DHAKA,Monitor,"18,500",1,2026-11-04
1005,,Sylhet,Headphone,3000,3,invalid_date
1006,Sadia Islam,Rajshahi,Laptop,"75,000",-2,2026-11-05
"""

with open("raw_sales_dirty.csv", "w", encoding="utf-8") as f:
    f.write(csv_content)

print("সফল! অগোছালো ডাটা ফাইল 'raw_sales_dirty.csv' তৈরি হয়েছে।")
