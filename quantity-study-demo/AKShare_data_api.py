'''
Author: StarryLei 1018485883@qq.com
Date: 2026-05-31 17:07:51
LastEditors: StarryLei 1018485883@qq.com
LastEditTime: 2026-06-01 00:03:10
FilePath: \AI-quantitative-trading\quantity-study-demo\AKShare_data_api.py
Description: 
'''
import akshare as ak

stock_zh_a_spot_df = ak.stock_zh_a_spot()
print(stock_zh_a_spot_df)
