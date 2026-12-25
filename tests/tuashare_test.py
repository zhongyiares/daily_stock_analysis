# 导入tushare
import tushare as ts
# 初始化pro接口

import akshare as ak

# 测试个股资金流向
df = ak.stock_individual_fund_flow(stock="301526", market="sh")
print(df.head())

# 测试主力资金流向
df2 = ak.stock_main_fund_flow(symbol="301526")
print(df2.head())