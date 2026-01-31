import tkinter as tk
from tkinter import ttk, filedialog
import tkinter.messagebox as msgbox
import sys,os
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
from program_tool import *
from calcuator import DataManager, StockDataCrawler, Calculator, Hyperlink
import threading
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import windows.add_window

CAP_UNIT = 100000000000

class SearchWindow(tk.Tk):
    # def __init__(self,master,title_name,update_portfolio):
    def __init__(self,title_name,update_portfolio):
        # ======== 전 처 리 ===========
        SIZEX = 1200
        SIZEY = 700
        # super().__init__(master)
        super().__init__()

        self.title(title_name)
        self.geometry(f"{SIZEX}x{SIZEY}")
        self.lift()
        self.focus_force()
        self.dm = DateTimeManager()
        self.data_manager = DataManager()
        self.data = self.data_manager.get_data()
        self.crawler = StockDataCrawler()
        self.cal = Calculator()
        self.link = Hyperlink()
        self.update_portfolio = update_portfolio
        # 백그라운드 스레딩에서 크롤링
        threading.Thread(target=self.update_market,daemon=True).start()

        #plt 한글깨짐설정
        plt.rcParams['font.family'] ='Malgun Gothic'
        plt.rcParams['axes.unicode_minus'] =False

        self.ticker = None
        self.is_search_sucess = False
        self.search_data = {}
        # =========================
        # 메인 프레임 (좌 / 우)
        # =========================
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True)

        left_frame = ttk.Frame(main_frame, width=700)
        right_frame = ttk.Frame(main_frame, width=500)

        left_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        right_frame.pack(side="right", fill="y", padx=10, pady=10)

        # =========================
        # LEFT 영역
        # =========================

        # 1. 단일 종목 검색 Entry
        search_left_frame = ttk.LabelFrame(left_frame,text="종목검색(이름/티커)")
        search_left_frame.pack(fill="x",pady=(0,1))

        # self.search_text = tk.Text(search_left_frame,font=("맑은 고딕",12),width=30,height=1)
        # self.search_text.pack(fill="x",padx=(0,5),side="left")
        self.search_entry = ttk.Entry(search_left_frame, font=("맑은 고딕", 12),width=30)
        self.search_entry.pack(fill="x", padx=(0, 5),side="left")

        search_left_btn = ttk.Button(search_left_frame,text="검색",command=self.search_mono)
        search_left_btn.pack(side="left")
        search_msg_frame = ttk.Frame(left_frame)
        search_msg_frame.pack(fill="x",pady=(0,2))
        self.msg_label = ttk.Label(search_msg_frame,text="크롤링 중...",foreground="blue")
        self.msg_label.pack(side="left")
        # 2. 종목 정보 표시 영역
        info_frame = ttk.LabelFrame(left_frame, text="종목 정보")
        info_frame.pack(fill="x", pady=(10,2))

        cols = ("시장구분","종목명","종목코드","주가","PER","PBR","EPS","BPS","DIV","DPS")
        col_id = ("Market","Name","Code","Close","PER","PBR","EPS","BPS","DIV","DPS")
        col_width = (20,40,20,40,20,20,20,20,20,20)
        self.info_tree = ttk.Treeview(info_frame,columns=col_id,show="headings",height=1)
        for idx in range(len(cols)):
            self.info_tree.heading(col_id[idx],text=cols[idx])
            self.info_tree.column(col_id[idx],width=col_width[idx],anchor="center")
        
        self.info_tree.pack(fill="both", expand=True,side="top")

        link_frame = ttk.Frame(info_frame)
        link_frame.pack(side="top",fill="both",expand=True,pady=(2,2),padx=(2,0))
        link_naver_label = ttk.Label(link_frame,text="네이버페이증권\n",foreground="blue",cursor="hand2",font=("맑은 고딕",10))
        link_naver_label.pack(fill="both",expand=False,side="left",padx=(0,10))
        link_fnguide_label = ttk.Label(link_frame,text="FnGuide\n",foreground="blue",cursor="hand2",font=("맑은 고딕",10))
        link_fnguide_label.pack(fill="both",expand=False,side="left",padx=(0,2))
        
        link_naver_label.bind("<Button-1>", lambda event:self.open_link(self.ticker,1))
        link_fnguide_label.bind("<Button-1>", lambda event:self.open_link(self.ticker,0))

        # 3. 그래프 표시 영역
        self.graph_frame = ttk.LabelFrame(left_frame, text="주가 그래프")
        self.graph_frame.pack(fill="both", expand=True, pady=10)

        self.graph_option_frame = tk.Frame(self.graph_frame)
        self.graph_option_frame.pack(fill = "x",expand=True,pady=(1,1),side="top")
        self.option_days_frame = ttk.LabelFrame(self.graph_option_frame,text="기간")
        self.option_line_frame = ttk.LabelFrame(self.graph_option_frame,text="이평선")
        self.option_amount_frame = ttk.LabelFrame(self.graph_option_frame,text="거래량")
        self.option_days_frame.pack(side="left",padx=(1,1))
        self.option_line_frame.pack(side="left",padx=(1,1))
        self.option_amount_frame.pack(side="left",padx=(1,1))
        self.option_day = tk.StringVar(value = "60일")
        self.option_line = tk.StringVar(value = "5일")
        self.option_amount = tk.StringVar(value = "표시")
        self.reload_btn = ttk.Button(self.graph_option_frame,text="차트 새로고침",padding=(5,5),command=self.draw_graph)
        self.reload_btn.pack(side="left",padx=(1,0))
        self.put_portfolio_btn = ttk.Button(self.graph_option_frame,text="포트폴리오에 산입하기",padding=(5,5),command=self.open_add_window)
        self.put_portfolio_btn.pack(side="right",expand=False,padx=(1,2))
        def _fill_frame(master,options,var):
            for option in options:
                ttk.Radiobutton(master,text=option,value=option,variable=var).pack(side="left",padx=5)
        _fill_frame(self.option_days_frame,("60일","120일","360일"),self.option_day)
        _fill_frame(self.option_line_frame,("미표시","표시"),self.option_line)
        _fill_frame(self.option_amount_frame,("미표시","표시"),self.option_amount)

        # self.graph_placeholder = ttk.Label(
        #     self.graph_frame, text="그래프 영역", anchor="center"
        # )
        # self.graph_placeholder.pack(fill="both", expand=True)
        self.fig = Figure(figsize=(6,4),dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.fig.patch.set_facecolor('#f0f0f0')
        self.ax.set_axis_off()
        self.canvas = FigureCanvasTkAgg(self.fig,master=self.graph_frame)
        self.graph1=self.canvas.get_tk_widget()
        self.graph1.pack(expand=True,fill="both",side="top")
        # =========================
        # RIGHT 영역
        # =========================
        user_settings = self.data["meta"]["user_settings"]

        # 1-a. 시장 선택 (라디오 버튼)
        market_frame = ttk.LabelFrame(right_frame, text="시장 선택")
        market_frame.pack(fill="x", pady=5)

        self.market_var = tk.StringVar(value=user_settings["market"])

        for market in ["코스피", "코스닥", "전체"]:
            ttk.Radiobutton(
                market_frame, text=market, value=market, variable=self.market_var
            ).pack(side="left", padx=5)

        # =========================
        # 범위 설정 공통 함수
        # =========================
        #user setting 불러오기
        
        def create_range_frame(parent, title,item_name,increment,_from:int,_to:int):
            frame = ttk.LabelFrame(parent, text=title)
            frame.pack(fill="x", pady=5)

            ttk.Label(frame, text="Min").grid(row=0, column=0, padx=5, pady=5)
            min_var = tk.IntVar(value=user_settings[item_name][0])
            if item_name == "cap":
                min_spin = ttk.Spinbox(frame, textvariable=min_var, width=10,increment=increment,from_=_from,to=_to,command=self.update_cap_label)
            else:
                min_spin = ttk.Spinbox(frame, textvariable=min_var, width=10,increment=increment,from_=_from,to=_to)

            min_spin.grid(row=0, column=1, padx=5)

            ttk.Label(frame, text="Max").grid(row=0, column=2, padx=5)
            max_var = tk.IntVar(value=user_settings[item_name][1])
            if item_name == "cap":
                max_spin = ttk.Spinbox(frame, textvariable=max_var, width=10,increment=increment,from_=_from,to=_to,command=self.update_cap_label)
            else:
                max_spin = ttk.Spinbox(frame, textvariable=max_var, width=10,increment=increment,from_=_from,to=_to)
            max_spin.grid(row=0, column=3, padx=5)

            return (min_var,max_var)

        # 1-b. PER
        self.per_min, self.per_max = create_range_frame(right_frame, "PER 범위","per",1,-1000,1000)

        # 1-c. PBR
        self.pbr_min, self.pbr_max = create_range_frame(right_frame, "PBR 범위","pbr",0.5,-100,100)

        # 1-d. 시가총액 (cap)
        self.cap_min, self.cap_max = create_range_frame(right_frame, "시가총액 범위(단위:1000억)","cap",10,1,10000)

        self.cap_format_label = ttk.Label(master=right_frame,text=f"시가총액 최소:{format_number(self.cap_min.get())}\n시가총액 최대 : {format_number(self.cap_max.get())}",font=("맑은 고딕",8,"normal"))
        self.cap_format_label.pack(fill="x",expand=False,pady=(1,1))

        # =========================
        # 2. 검색 버튼
        # =========================
        search_button = ttk.Button(right_frame, text="조건 검색",command=self.search_by_condition)
        search_button.pack(fill="x", pady=10)

        # =========================
        # 3. 검색 결과 리스트 (스크롤)
        # =========================
        result_frame = ttk.LabelFrame(right_frame, text="검색 결과")
        result_frame.pack(fill="both", expand=True)

        self.result_tree = ttk.Treeview(result_frame,columns=("0","1","2","3"),show="headings")
        self.result_tree.bind("<Double-1>",self.move_left)
        self.col_name = ("기업이름","종목코드","per","pbr")
        col_width = (80,50,30,30)
        for i in range(4):
            self.result_tree.heading(str(i),text=self.col_name[i])
            self.result_tree.column(str(i),anchor="center",width=col_width[i])
        
        result_tree_sbar = ttk.Scrollbar(result_frame,orient="vertical",command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=result_tree_sbar.set)

        self.result_tree.grid(row=0,column=0,sticky="nsew")
        result_tree_sbar.grid(row=0,column=1,sticky="ns")
        result_frame.rowconfigure(0,weight=1)
        result_frame.columnconfigure(0,weight=1)


        # =========================
        # 4. 엑셀로 만들기 버튼
        # =========================
        self.result_row = []
        excel_button = ttk.Button(right_frame, text="엑셀로 저장",command=self.save_result_excel)
        excel_button.pack(fill="x", pady=10)


    def search_mono(self,stock_name = ""):
        #표 초기화
        for item in self.info_tree.get_children():
            self.info_tree.delete(item)

        ticker_or_name = self.search_entry.get()
        if stock_name != "":
            ticker_or_name = stock_name
        # ticker_or_name = self.search_text.get("1,0","end-1c")
        #검색최적화
        ticker_or_name.replace(" ","")
        ticker_or_name = ticker_or_name.lower()

        res = self.crawler.search_stock_mono(ticker_or_name)
        if res == None:
            self.is_search_sucess = False
            self.msg_label.config(text="검색 결과가 없습니다",foreground="red")
        else:
            self.is_search_sucess = True
            self.msg_label.config(text="검색 성공",foreground="blue")
            #cols = ("시장구분","종목명","종목코드","주가","PER","PBR","EPS","BPS","DIV","DPS")
            cols = ("Market","Name","Code","Close","PER","PBR","EPS","BPS","DIV","DPS")
            datalist = []
            for col in cols:
                datalist.append(res[col])
            self.info_tree.insert("","end",values=tuple(datalist))
            #graph
            self.ticker = res["Code"]
            self.draw_graph()
            # threading.Thread(target=lambda: self.draw_graph(res["Code"],60),daemon=True).start()
            self.search_data.clear()
            self.search_data = {"Code":res["Code"],"Name":res["Name"]}

    def draw_graph(self):
        if self.ticker == None:
            return

        opt_duration = int(self.option_day.get()[0:-1])
        opt_line = True if self.option_line.get() == "표시" else False
        opt_amount = True if self.option_amount.get() == "표시" else False

        #옵션에 맞게끔 그래프 그리는 코드 짜야함

        self.ax.clear()
        self.fig.patch.set_facecolor("#412f2f")
        # self.fig.patch.set_alpha(0)
        self.ax.patch.set_alpha(0)
        df = self.crawler.get_company_price_data(self.ticker,opt_duration)
        #ma 처리
        ma_periods = [5,20,60]
        ma_colors = {5:"black",20:"orange",60:"green"}
        if opt_line == True:
            for ma in ma_periods:
                df[f'MA{ma}'] = df['종가'].rolling(ma).mean()

        for i in range(len(df)):
            open_price = df.iloc[i]['시가']
            close_price = df.iloc[i]['종가']
            high = df.iloc[i]['고가']
            low = df.iloc[i]['저가']
            date = df.index[i]

            barcolor = 'red' if close_price >= open_price else 'blue' # type: ignore

            # 꼬리 (High-Low)
            self.ax.plot([date, date], [low, high], color=barcolor, linewidth=1)

            # 몸통 (Open-Close)
            self.ax.bar(
                date,
                abs(close_price - open_price),
                bottom=min(open_price, close_price),
                color=barcolor,
                width=0.6
            )
        for ma,color in ma_colors.items():
            # self.ax.plot(df.index.map(lambda x : df.index.get_loc(x)),df[f'MA{ma}'],label=f'MA{ma}',color=color,linewidth=1.5)
            pass
        # self.ax.legend()
        self.ax.xaxis.set_major_locator(mdates.DayLocator(interval=(opt_duration//7)))
        self.ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        self.ax.set_title(f"{self.search_entry.get()}")
        self.ax.set_xlabel("날짜")
        self.ax.set_ylabel("가격")
        self.ax.grid()
        self.fig.patch.set_facecolor('#f0f0f0')
        # self.fig.patch.set_alpha(0)
        # self.ax.set_alpha(0)
        self.canvas.draw()
        

    def update_market(self):
        self.crawler.update_market()
        def done():
            self.msg_label.config(text="대소문자/띄어쓰기상관없이 종목/코드를 입력하세요")
        self.after(0,done)
    
    def open_link(self,ticker,site):
        self.link.open_link(ticker,site)
    
    def open_add_window(self):
        if self.is_search_sucess == False:
            return
        new_win = windows.add_window.AddWindow(master=self,title_name=f"{self.ticker} 산입",update=self.update_portfolio,data=self.search_data)
    
    def update_cap_label(self):
        try:
            max = self.cap_max.get() * CAP_UNIT
            min = self.cap_min.get() * CAP_UNIT
            self.cap_format_label.config(text=f"시가총액 최소:{format_number(min)}\n시가총액 최대 : {format_number(max)}",font=("맑은 고딕",8,"normal"))
        except tk.TclError:
            self.cap_format_label.config("error")
    
    def search_by_condition(self):
        #update user settings
        per_min = self.per_min.get() ; per_max = self.per_max.get()
        pbr_min = self.pbr_min.get() ; pbr_max = self.pbr_max.get()
        cap_min = self.cap_min.get() ; cap_max = self.cap_max.get()
        market = self.market_var.get()

        self.data["meta"]["user_settings"] = {
            "per" : [per_min,per_max],
            "pbr" : [pbr_min,pbr_max],
            "cap" : [cap_min,cap_max],
            "market" : market
        }

        self.data_manager.write_data(self.data)

        #search
        res = self.crawler.get_company_list_by_conditions(per_min,per_max,pbr_min,pbr_max,cap_min * CAP_UNIT,cap_max * CAP_UNIT,market)
        self.result_row = list(res)

        #initialize and insert
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)

        for row in res:
            self.result_tree.insert("","end",values=row)
        
    #이제 행 더블 클릭하면 왼쪽에 나타나는 (그래프 영역) 로직 짜야함 + 엑셀로 저장 

    def move_left(self,event):
        item_ = self.result_tree.selection()
        if not item_:
            return
        item_id = item_[0]
        item = self.result_tree.item(item_id)
        # print(item["values"])
        stock_name = item['values'][0]
        self.search_mono(stock_name)

    def save_result_excel(self):
        today = self.dm.formatted_today

        file_path = filedialog.asksaveasfilename(
            title="엑셀로 저장",
            defaultextension=".xlsx",
            initialfile=f"종목검색표{today}",
            filetypes=[
                ("엑셀파일","*.xlsx"),
                ("모든파일","*.*")
            ]
        )
        if not file_path:
            return
        
        try:
            # rows = []
            # for row_id in self.result_tree.get_children():
            #     rows.append(self.result_tree.item(row_id)["values"])
            self.data_manager.save_list_excel(data=self.result_row,columns=self.col_name,path=file_path)


        except Exception as e:
            msgbox.showerror("에러",f"{e}")



if __name__ == "__main__":
    # root = tk.Tk()
    # win = SearchWindow(root,"jin",lambda x : x+3)
    # win.mainloop()

    root = SearchWindow(title_name="종목검색 시스템",update_portfolio=lambda x : x+3)
    root.mainloop()