import tkinter as tk
from tkinter import ttk
from tkinter import messagebox as msgbox
import sys,os
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
from program_tool import *
from calcuator import DataManager

class ItemCheckWindow(tk.Toplevel):
    SIZEX = 660
    SIZEY = 390

    def __init__(self,master,title_name,item_name,update):
        super().__init__(master)
        self.title(title_name)
        self.geometry(f"{ItemCheckWindow.SIZEX}x{ItemCheckWindow.SIZEY}")
        self.item_name = item_name
        self.data_manager = DataManager()
        self.update = update
        self.lift()
        self.focus_force()
        try:
            self.item_info = self.data_manager.get_item(item_name)
            self.cash_info = self.data_manager.get_item("현금")
            if len(self.item_info) == 0:
                raise KeyError
        except:
            msgbox.showerror("warning","정보가 없습니다.")
            self.destroy()
        
        #==== frame ====

        top_frame = ttk.Frame(self); top_frame.pack(side="top",pady=5,fill="both")
        mid_frame = ttk.Frame(self); mid_frame.pack(side="top",pady=5,fill="both")
        mid_left_frame = ttk.Frame(mid_frame); mid_left_frame.pack(side="left",padx=5,fill="both")
        mid_right_frame = ttk.Frame(master=mid_frame); mid_right_frame.pack(side="right",padx=5,fill="both")
        bottom_frame = ttk.Frame(self); bottom_frame.pack(side="top",pady=5,fill="both")

        left_top_frame = ttk.LabelFrame(mid_left_frame,text="보유상황",labelanchor="n"); left_top_frame.pack(side="top",fill="both",pady=5)

        left_mid_frame = ttk.Frame(mid_left_frame); left_mid_frame.pack(side="top",fill="both",pady=5)
        buy_frame = ttk.LabelFrame(left_mid_frame,text="매수",labelanchor="n"); buy_frame.pack(side="left",fill="both",padx=(0,2))
        sell_frame = ttk.LabelFrame(left_mid_frame,text="매도",labelanchor="n"); sell_frame.pack(side="right",fill="both",padx=(2,0))

        left_bottom_frame = ttk.LabelFrame(mid_left_frame,text="수수료계산기(KB)",labelanchor="n"); left_bottom_frame.pack(side="top",fill="both",pady=5)

        #==== widgets ====
        BUTTON_H = 1
        BUTTON_W = 10

        title_label = ttk.Label(top_frame,text=f"{self.item_name}"); title_label.pack(side="top")

        curr1_label = ttk.Label(left_top_frame,text=f"보유주식 {self.item_info['amount']}주"); curr1_label.pack(side="top",pady=1) # type: ignore
        curr2_label = ttk.Label(left_top_frame,text=f"보유총액 {self.item_info['total']}원"); curr2_label.pack(side="top",pady=1) # type: ignore
        curr3_label = ttk.Label(left_top_frame,text=f"현재가격 (크롤로직필요)원"); curr3_label.pack(side="top",pady=1)

        buy_price_frame = ttk.Frame(buy_frame); buy_price_frame.pack(side="top",fill="both",pady=5)
        buy_stock_frame = ttk.Frame(buy_frame); buy_stock_frame.pack(side="top",fill="both",pady=5)
        self.buy_price_entry = ttk.Entry(buy_price_frame); self.buy_price_entry.pack(side="left",fill="both",padx=(2,1))
        buy_price_label = ttk.Label(buy_price_frame,text="원"); buy_price_label.pack(side="left",fill="both",padx = (3,1))
        self.buy_stock_entry = ttk.Entry(buy_stock_frame); self.buy_stock_entry.pack(side="left",fill="both",padx=(2,1))
        buy_stock_label = ttk.Label(buy_stock_frame,text="주"); buy_stock_label.pack(side="left",fill="both",padx = (3,1))
        buy_btn = ttk.Button(buy_frame,text="매수",command=self.buy); buy_btn.pack(side="top",pady = (3,2))

        sell_price_frame = ttk.Frame(sell_frame); sell_price_frame.pack(side="top",fill="both",pady=5)
        sell_stock_frame = ttk.Frame(sell_frame); sell_stock_frame.pack(side="top",fill="both",pady=5)
        self.sell_price_entry = ttk.Entry(sell_price_frame); self.sell_price_entry.pack(side="left",fill="both",padx=(3,1))
        sell_price_label = ttk.Label(sell_price_frame,text="원"); sell_price_label.pack(side="left",fill="both",padx = (3,1))
        self.sell_stock_entry = ttk.Entry(sell_stock_frame); self.sell_stock_entry.pack(side="left",fill="both",padx=(3,1))
        sell_stock_label = ttk.Label(sell_stock_frame,text="주"); sell_stock_label.pack(side="left",fill="both",padx = (3,1))
        sell_btn = ttk.Button(sell_frame,text="매도",command=self.sell); sell_btn.pack(side="top",pady = (3,2))




    
    def buy(self):
        buy_price = int(self.buy_price_entry.get())
        buy_stock = int(self.buy_stock_entry.get())

        if buy_price > self.cash_info["total"]:
            msgbox.showerror("warning","보유현금이 부족합니다")
            return

        self.item_info["total"] += buy_price
        self.item_info["amount"] += buy_stock
        self.cash_info["total"] -= buy_price

        self.data_manager.write_item("현금",self.cash_info)
        self.data_manager.write_item(self.item_name,self.item_info)

        self.update()

    
    def sell(self):
        sell_price = int(self.sell_price_entry.get())
        sell_stock = int(self.sell_stock_entry.get())

        if sell_stock > self.item_info["amount"]:
            msgbox.showerror("warning","보유주식이 부족합니다")
            return

        self.item_info["total"] -= sell_price
        self.item_info["amount"] -= sell_stock
        self.cash_info["total"] += sell_price

        self.data_manager.write_item("현금",self.cash_info)
        self.data_manager.write_item(self.item_name,self.item_info)

        self.update()

class CashCheckWindow(tk.Toplevel):
    SIZEX = 250
    SIZEY = 200
    def __init__(self,master,update):
        self.update = update
        super().__init__(master)
        self.title("보유현금수정")
        self.geometry(f"{CashCheckWindow.SIZEX}x{CashCheckWindow.SIZEY}")
        self.lift()
        self.focus_force()
        self.data_manager = DataManager()
        self.cash_info = self.data_manager.get_item("현금")
        
        frame_radio = ttk.Frame(self)
        frame_radio.pack(side="top",pady=(10,5))
        
        self.type_var = tk.StringVar(value="원화")
        types = ["원화", "달러"]
        for t in types:
            ttk.Radiobutton(frame_radio, text=t, value=t, variable=self.type_var).pack(side="left", padx=5)
        
        frame_input = ttk.Frame(self)
        frame_input.pack(side="top",fill="both",pady=(20,20))
        self.entry_cash = ttk.Entry(frame_input,width=20)
        self.entry_cash.pack(side="left",padx=20)
        label_cash = ttk.Label(frame_input,text="원/달러")
        label_cash.pack(side="left",fill="x")

        frame_btn = ttk.Frame(self)
        frame_btn.pack(side="top",fill="both",pady=(30,5))
        btn_change = ttk.Button(frame_btn,text="변경",command=self.change)
        btn_change.pack(side="left",padx=(40,5))
        btn_add = ttk.Button(frame_btn,text="추가",command=self.add)
        btn_add.pack(side="left")

    def change(self):
        self.rate = 1
        if self.type_var.get() == "달러":
            self.rate = 1470
        self.cash_info["total"] = int(self.entry_cash.get())
        self.data_manager.write_item("현금",self.cash_info)
        self.update()
        self.destroy()

    
    def add(self):
        self.rate = 1
        if self.type_var.get() == "달러":
            self.rate = 1470
        self.cash_info["total"] += int(self.entry_cash.get())
        self.data_manager.write_item("현금",self.cash_info)
        self.update()
        self.destroy()

        


if __name__ == "__main__":
    def sayhello():
        print("hi")
    base = tk.Tk()
    win = ItemCheckWindow(base,"test","삼성전자",sayhello)

    base.mainloop()