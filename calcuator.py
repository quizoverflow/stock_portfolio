import matplotlib.pyplot as plt
import mplfinance as mpf
from program_tool import *
import pandas as pd
import FinanceDataReader as fdr
from pykrx import stock
import sys,os
import webbrowser


PATH = os.path.abspath(os.path.dirname(__file__))

class Calculator:
    
    def __init__(self) -> None:
        #plt 한글깨짐설정
        plt.rcParams['font.family'] ='Malgun Gothic'
        plt.rcParams['axes.unicode_minus'] =False

        self.data_manager = DataManager()


    def calculate_ratio(self):
        items = self.data_manager.get_items()
        if len(items) == 0 :
            return None
        total_sum = 0
        for name,value in items.items():
            total_sum += value["total"]
        for name,value in items.items():
            value["ratio"] = round( ((value["total"] / total_sum ) * 100), 2)
        self.data_manager.write_items(items)
    

    def update_circle_ax(self,ax):
        ratio = []
        labels = []
        items = self.data_manager.get_items()
        for name,value in items.items():
            ratio.append(value["total"])
            labels.append(name)
        ax.pie(ratio,labels=labels,autopct="%.2f%%")
    
    def get_trade_charge(self,price,type:str) -> tuple:
        hts:float; mts:float
        thousand = 10000000
        if type == "stock":
            mts = 0.001973 * price
            if price < thousand:
                hts = 0.001573 * price + 1000
            elif price < 5 * thousand:
                hts = 0.001273 * price + 2000
            elif price < 10 * thousand:
                hts = 0.000873 * price
            else:
                hts = 0.000773 * price
        elif type == "etf":
            mts = 0.001978 * price
            if price < thousand:
                hts = 0.001578 * price + 1000
            elif price < 5 * thousand:
                hts = 0.001278 * price + 2000
            elif price < 10 * thousand:
                hts = 0.000878 * price
            else:
                hts = 0.000778 * price
            
        return (hts,mts)

@singleton
class StockDataCrawler():
    def __init__(self) -> None:
        self.dm = DataManager()
        self.date = DateTimeManager()
        self.is_updated = False
        self.data = self.dm.get_data()
        self.last_update_date = self.data["meta"]["market_update"]
        self.krx = pd.DataFrame()
        if self.last_update_date != "":
            days = self.date.get_day_passed(self.last_update_date)
            if days < 1 :
                self.krx = self.dm.get_market_feather()
                self.is_updated = True
            # else:
            #     self.update_market_sub_thread()

    

    def update_market(self):
        if self.is_updated == False:
            df_company = fdr.StockListing('KRX')
            df_fundamental = stock.get_market_fundamental_by_ticker(self.date.formatted_today,market="ALL",alternative=True)
            df_res = df_company.join(df_fundamental,on="Code",how="inner")
            #검색최적화
            df_res["Name_norm"] = (
                df_res["Name"].str.lower()
            )
            self.dm.write_market_feather(df_res)
            self.data["meta"]["market_update"] = self.date.formatted_today
            self.dm.write_data(self.data)
            self.krx = df_res
    #없으면 None 있으면 딕셔너리
    #Code ISU_CD Name Market Dept Close ChangeCode Changes ChagesRatio Open High Low Volume  Amount Marcap Stocks MarketId BPS PER PBR EPS DIV DPS Name_norm
    #005930  KR7005930003  삼성전자  KOSPI 160700  1 1200 0.75  162600  163200  160200  16722667  2709749828850  951285814065400  5919637922 STK  57951  32.46  2.77  4950  0.9  1446
    def search_stock_mono(self,name_code):
        try:
            result = self.krx[(self.krx["Name_norm"] == name_code) | (self.krx["Code"] == name_code)]
            return result.iloc[0].to_dict()
        except:
            return None
    
    def get_company_fundamental(self,code):
        return stock.get_market_fundamental(self.date.formatted_today,self.date.formatted_today,code)
    
    def get_company_price_data(self,ticker:str,duration:int)->pd.DataFrame:
        end = self.date.formatted_today
        start = self.date.get_past_time(duration)

        res = stock.get_market_ohlcv_by_date(fromdate=start,todate=end,ticker=ticker)
        return res

    def get_company_list_by_conditions(self,per_min,per_max,pbr_min,pbr_max,cap_min,cap_max,market):
        market_list = []
        if market == "전체":
            market_list = ["KOSPI","KOSDAQ"]
        elif market == "코스피":
            market_list = ["KOSPI"]
        elif market == "코스닥":
            market = ["KOSDAQ"]

        res = self.krx[
            (self.krx['Market'].isin(market_list)) &
            (self.krx['PER'].between(per_min,per_max)) &
            (self.krx['PBR'].between(pbr_min,pbr_max)) &
            (self.krx['Marcap'].between(cap_min,cap_max))
        ]

        return tuple(zip(res['Name'],res['Code'],res['PER'],res['PBR']))



@singleton
class DataManager:
    def __init__(self) -> None:
        PATH = os.path.abspath(os.path.dirname(__file__))
        self.data_path = os.path.join(PATH,"data//data.json")
        self.market_path = os.path.join(PATH,"data//market.feather")

    def get_market_feather(self) -> pd.DataFrame:
        return pd.read_feather(self.market_path)
    
    def write_market_feather(self,data:pd.DataFrame):
        data.to_feather(self.market_path)
    
    def read_company_feather(self) -> pd.DataFrame:
        res = pd.read_feather(self.market_path)
        return res


    def get_data(self):
        return read_json(self.data_path)
    
    def write_data(self,data:dict):
        write_json(self.data_path,data)
    
    def get_item(self,name) ->dict:
        items:dict = self.get_items()
        if name not in items.keys():
            return {}
        return items[name]

    def get_items(self):
        return read_json(self.data_path)["item"]
    
    #one item
    def write_item(self,item_name:str,item:dict):
        data = self.get_data()
        data["item"][item_name] = item
        self.write_data(data)
    
    #all items
    def write_items(self,items:dict):
        data = self.get_data()
        data["item"] = items
        self.write_data(data)

    #change 겸용
    def add_item(self,name,dict):
        data = self.get_data()
        data["item"][name] = dict
        write_json(self.data_path,data)
    
    def delete_item(self,name):
        data = self.get_data()
        del data["item"][name]
        write_json(self.data_path,data)
    
    def save_list_excel(self,data:list,columns,path):
        df = pd.DataFrame(data,columns=columns)
        df.to_excel(path,index=False)

@singleton
class Hyperlink:
    def open_link(self,ticker,site:int):
        if site not in (0,1):
            return
        if ticker == None or ticker == "":
            return
        fnguide =f"https://comp.fnguide.com/SVO2/ASP/SVD_main.asp?pGB=1&gicode=A{ticker}&cID=AA&MenuYn=Y&ReportGB=&NewMenuID=11&stkGb=&strResearchYN="
        naver = f"https://finance.naver.com/item/dart.naver?code={ticker}"
        link = (fnguide,naver)
        webbrowser.open(link[site])


def main():
    dm = DataManager()
    crawler = StockDataCrawler()

    # df = crawler.get_company_price_data("005930",10)

    print(crawler.krx.head(1))



if __name__ == "__main__":
    main()



