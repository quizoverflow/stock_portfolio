from calcuator import Calculator,DataManager
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from program_tool import *
from windows.add_window import AddWindow
from windows.item_check_window import ItemCheckWindow,CashCheckWindow
from windows.search_window import SearchWindow

class App:
    SIZEX = 750; SIZEY = 420
    def __init__(self):
        self.cal = Calculator()
        self.data = DataManager()
        self.root = tk.Tk()
        self.root.title("Stock Portfolio")
        self.root.geometry(f"{App.SIZEX}x{App.SIZEY}")
        self.root.resizable(False, False)
        
        #====frame====
        top_frame = ttk.Frame(self.root)


        mid_frame = ttk.Frame(self.root)
        graph_frame = ttk.Frame(mid_frame)
        numeric_frame = ttk.Frame(mid_frame)
        listbox_frame = ttk.Frame(numeric_frame)
        btn_frame = ttk.Frame(mid_frame)
        graph_frame.pack(side="left",pady=5)
        numeric_frame.pack(expand=True,side="left")
        listbox_frame.pack(expand=True,side="top")
        btn_frame.pack(expand=True,side="right")

        bottom_frame = ttk.Frame(self.root)

        #===widget====
        #       title
        title = ttk.Label(top_frame, text="Stock portfolio")
        title.pack(expand=True)
        #       graph
        self.fig = Figure(figsize=(4,4),dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig,graph_frame)
        circle_graph = self.canvas.get_tk_widget()
        circle_graph.pack(fill="both",expand=True)
        self.update_circle_graph()

        #       numeric(listbox)
        sbar = ttk.Scrollbar(listbox_frame)
        sbar.pack(side="right",fill="y")
        self.listbox = tk.Listbox(listbox_frame,yscrollcommand=sbar.set,height=22)
        self.listbox.pack(side="left",fill="both",expand=True)
        self.evaluation_label = ttk.Label(numeric_frame,text="평가금액 : ")
        self.evaluation_label.pack(side="bottom")
        self.listbox.bind("<Double-Button-1>",self.open_item_check_window)

        #       button (구성종목변경,주가반영)
        btn_delete = ttk.Button(btn_frame,text="선택삭제",width=15,command=self.delete)
        btn_change = ttk.Button(btn_frame,text="구성추가",width=15,command=self.add)
        btn_profit = ttk.Button(btn_frame,text="종목별 수익률",width=15)
        btn_reflect = ttk.Button(btn_frame,text="주가반영",width=15,command=self.refelect)
        btn_backtest = ttk.Button(btn_frame,text="조건별종목검색",width=15,command=self.search)

        btn_delete.pack(side = "top",pady=5)
        btn_change.pack(side="top",pady=5)
        btn_profit.pack(side="top",pady=5)
        btn_reflect.pack(side="top",pady=5)
        btn_backtest.pack(side="top",pady=5)

        top_frame.pack(side="top",pady=5)
        mid_frame.pack(side="top",pady=1)
        bottom_frame.pack(side="top",pady=1)

        self.update_listbox()
    
    def update_listbox(self):
        #initialize
        self.listbox.delete(0,tk.END)
        first_line = "  종류  "+ " "+"       총계(만원)"
        self.listbox.insert(tk.END,first_line)
        items = self.data.get_items()
        sum = 0
        for item,value_dict in items.items(): # type: ignore
            sum += value_dict["total"]
            total = str(value_dict["total"] // 10000)
            line = item
            for _ in range(18 - len(total) - len(item)):
                line += " "
            line += total
            self.listbox.insert(tk.END,line)
        
        self.evaluation_label.config(text=f"평가금액 : {sum //10000}만 {sum % 10000}원")
            
    def update_circle_graph(self):
        self.ax.clear()
        self.ax.set_axis_off()
        self.cal.update_circle_ax(self.ax)
        self.canvas.draw()
    
    def update_main(self):
        self.update_circle_graph()
        self.update_listbox()

    #===button action method===
    def add(self):
        win = AddWindow(self.root,"종목추가",lambda:(self.update_circle_graph(),self.update_listbox()))

    def refelect(self):
        pass
    def search(self):
        win = SearchWindow("조건별종목검색",self.update_main)
        # win = SearchWindow(self.root,"조건별종목검색",self.update_main)

    def delete(self):
        to_del = list(self.listbox.curselection())
        to_del.sort(reverse=True)
        if len(to_del) > 0:
            for idx in to_del:
                #delete logic
                try:
                    line = self.listbox.get(idx)
                    key = line.split()[0]
                    self.data.delete_item(key)
                except Exception as e:
                    pass
                self.listbox.delete(idx)
        self.update_circle_graph()
    
    #===listbox d-click action method===
    def open_item_check_window(self,event):
        selection = self.listbox.curselection()
        if not selection:
            return
        line = self.listbox.get(selection[0])
        item_name = line.split()[0]

        if item_name == "현금":
            win = CashCheckWindow(self.root,self.update_main)
        else:
            win = ItemCheckWindow(self.root,"종목확인",item_name,self.update_main)
    

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = App()
    app.run()
