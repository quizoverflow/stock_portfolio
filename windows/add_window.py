import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as msgbox
import sys,os
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
from program_tool import *
from calcuator import DataManager

class AddWindow(tk.Toplevel):
    
    def __init__(self,master,title_name,update,data:dict={}):
        self.update = update
        SIZEX = 350
        SIZEY = 320
        super().__init__(master)
        self.title(title_name)
        self.geometry(f"{SIZEX}x{SIZEY}")
        self.lift()
        self.focus_force()
        dm = DateTimeManager()
        self.data_manager = DataManager()
        self.search_data = data
        fyear = dm.year
        fmonth = dm.month
        fday = dm.day

        # 1. Type 라디오 버튼, 이름버튼
        #   radio
        self.type_var = tk.StringVar(value="주식")
        frame_type = ttk.LabelFrame(self, text="Type")
        frame_type.pack(fill="x", padx=10, pady=5)

        frame_radio = ttk.Frame(frame_type)
        frame_radio.pack(fill='x',side="top",pady=(0,5))

        types = ["현금", "채권", "주식", "가상화폐","기타"]
        for t in types:
            ttk.Radiobutton(frame_radio, text=t, value=t, variable=self.type_var).pack(side="left", padx=5)
        #   name
        frame_name = ttk.Frame(frame_type)
        frame_name.pack(fill="x",side="top",pady=(0,2))
        ttk.Label(frame_name,text="이름(주식,원화..etc)").pack(side="left")
            
        self.name_entry = ttk.Entry(frame_name)
        self.name_entry.pack(side="left",padx=(5,0))
        if "Name" in self.search_data.keys():
            self.name_entry.insert(0,self.search_data["Name"])
        #   ticker
        frame_ticker = ttk.Frame(frame_type)
        frame_ticker.pack(fill='x',side="top")
        ttk.Label(frame_ticker,text="티커(필요시)").pack(side="left")
        self.ticker_entry = ttk.Entry(frame_ticker)
        self.ticker_entry.pack(side="left",padx=(5,0))
        if "Code" in self.search_data.keys():
            self.ticker_entry.insert(0,self.search_data["Code"])

        # 2. 수량 입력
        frame_money = ttk.LabelFrame(self,text = "수량")
        frame_money.pack(fill='x',padx=10,pady=5)
            # 2.1 매수량
        frame_qty = ttk.Frame(frame_money)
        frame_qty.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame_qty, text="매수총액:").pack(side="left")
        self.qty_entry = ttk.Entry(frame_qty)
        self.qty_entry.pack(side="left", padx=5)

            # 2.2 수량
        frame_stock = ttk.Frame(frame_money)
        frame_stock.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame_stock, text="수량:").pack(side="left")
        self.amount_entry = ttk.Entry(frame_stock)
        self.amount_entry.pack(side="left", padx=5)


        # 4. 연/월/일 입력
        frame_date = ttk.LabelFrame(self,text="추가일")
        frame_date.pack(fill="x", padx=10, pady=5)

        self.year_var = tk.IntVar(value=fyear)
        self.month_var = tk.IntVar(value=fmonth)
        self.day_var = tk.IntVar(value = fday)

        ttk.Label(frame_date, text="날짜:").pack(side="left")

        ttk.Entry(frame_date, width=6, textvariable=self.year_var).pack(side="left")
        ttk.Label(frame_date, text="년").pack(side="left")

        ttk.Entry(frame_date, width=4, textvariable=self.month_var).pack(side="left")
        ttk.Label(frame_date, text="월").pack(side="left")

        ttk.Entry(frame_date, width=4, textvariable=self.day_var).pack(side="left")
        ttk.Label(frame_date, text="일").pack(side="left")

        # -------------------------------
        # 5. 확인 / 닫기 버튼
        # -------------------------------
        frame_btn = ttk.Frame(self)
        frame_btn.pack(fill="x", padx=10, pady=(0,20),side="bottom")

        ttk.Button(frame_btn, text="확인", command=self.on_confirm).pack(side="left",padx=(100,5))
        ttk.Button(frame_btn, text="닫기", command=self.on_close).pack(side="left",padx=(0,50))


    def on_confirm(self):
        
        try:
            name = self.name_entry.get()
            typee = self.type_var.get()
            ticker = self.ticker_entry.get()
            total = int(self.qty_entry.get())
            amount = int(self.amount_entry.get())
            year = str(self.year_var.get()) ; month = str(self.month_var.get()) ; day = str(self.day_var.get())
        except Exception as e:
            msgbox.showerror("warning",f"{e}")

        #validation check
        check = True
        if int(year) > 3000 or int(year) < 1000:
            check = False
        if int(month) > 12 or int(month) < 1 :
            check = False
        if int(day) > 31 or int(day) < 1 :
            check = False

        if check == False:
            msgbox.showerror("warning","날짜정보가 바르지 않습니다")
        
        else:
            res = {}
            res["type"] = typee
            res["ticker"] = ticker
            res["total"] = total
            res["amount"] = amount
            res["date"] = f"{year}-{month}-{day}" 
            self.data_manager.add_item(name,res)
            self.update()
            self.destroy()

    def on_close(self):
        self.destroy()
