import tkinter, math, os, sys

# تابعی برای پیدا کردن مسیر واقعی فایل‌ها
# (هم در حالت اجرای فایل .py و هم در حالت اجرای فایل .exe)
def resource_path(relative_path):
    try:
        # اگر برنامه به صورت exe ساخته شده باشد،
        # PyInstaller فایل‌ها را در یک پوشه موقت استخراج می‌کند
        # آدرس آن پوشه موقت داخل sys._MEIPASS قرار می‌گیرد
        base_path=sys._MEIPASS
    except AttributeError:
        # اگر برنامه به صورت عادی از فایل py. اجرا شده باشد،
        # متغیر MEIPASS_ وجود ندارد و خطا رخ می‌دهد.
        # در این حالت مسیر پوشه فعلی پروژه را می‌گیریم.
        base_path=os.path.abspath(".")

    # چسباندن مسیر اصلی به نام فایل
    # مثال:
    # base_path= "D:\\Projects\\Delta"
    # relative_path= "icon.ico"
    #
    # خروجی:
    # D:\Projects\Delta\icon.ico
    return os.path.join(base_path, relative_path)
#------------------------------------------------
# نمونه استفاده:
# self.iconbitmap(resource_path("icon.ico"))
#
# حالت py:
# D:\Projects\Delta\icon.ico
#
# حالت exe:
# C:\Users\User\AppData\Local\Temp\_MEIxxxx\icon.ico

class Calculator(tkinter.Tk):

    def __init__(self):
        super().__init__()
        self.geometry("960x310")
        self.resizable(0, 0)
        # تنظیم آیکن پنجره برنامه
        self.iconbitmap(resource_path("images/icon.ico"))
        self.title("Scientific Calculator")

        self.op=None
        self.number1=None
        self.waiting_second=False
        self.error_state=False #وضعیت ارور که اگر True بشه سلسله اتفاقاتی می افتد
        self.op_symbol=""

        self.create_widgets()
        self.locate_widgets()
        self.mainloop()

    def set_display(self, text):
        self.display.config(state="normal")
        self.display.delete(0, tkinter.END)
        self.display.insert(0, text)
        self.display.config(state="disabled")

    def get_display(self):
        return self.display.get().strip()

    def show_number(self, data):
        if self.error_state: #اگر برنامه با ارور ناخواسته روبرو شد از متد خارح شود
            return
        current=self.get_display()

        # اگر منتظر عدد دوم هستیم و الان فقط عملگر روی صفحه است
        # نمایشگر رو خالی کن تا عدد دوم از صفر شروع بشه
        # وضعیت "در انتظار عدد دوم" رو هم False کن
        if self.waiting_second and current==self.op_symbol:
            current=""
            self.waiting_second=False

        #اگه توی عدد فعلی قبلاً یه نقطه وجود داره
        # یعنی کاربر داره تلاش می‌کنه دوباره نقطه بزنه که غلطه
        # اگه عدد فعلی خالیه یعنی هنوز عددی وارد نشده،
        # ولی کاربر داره با نقطه شروع می‌کنه
        # اون‌وقت برای جلوگیری از خطا، به‌جاش 0 میذاریم
        if data==".":
            if "." in current:
                return
            if current=="":
                current="0"

        if current=="0" and data != ".":
            current=""

        self.set_display(current+data)

    def clear_all(self):
        self.set_display("")
        self.op=None
        self.number1=None
        self.waiting_second=False
        self.op_symbol=""
        self.error_state=False
        self.enable_all_buttons()

    def clear(self):
        if self.error_state:
            self.clear_all()
            return
        current=self.get_display()
        if current:
            self.set_display(current[:-1])

    def set_operator(self, operator):
        if self.error_state: #اگر برنامه با ارور ناخواسته روبرو شد از متد خارح شود
            return
        current=self.get_display()
        if current=="":
            return
        if self.waiting_second and current==self.op_symbol:
            # اگه ما الان منتظر عدد دومیم
            # و هنوز فقط همون عملگر روی نمایشگره مثلاً + ،
            # یعنی کاربر دارد عملگر را عوض می‌کند
            self.op=operator
            self.op_symbol=operator
            self.set_display(self.op_symbol)
            return
        try:
            a=float(current)
        except:
            return self.display_error("Invalid Input")

        self.number1=a
        self.op=operator
        self.op_symbol=operator
        self.waiting_second=True
        self.set_display(self.op_symbol)

    def toggle_sign(self):
        if self.error_state:
            return

        current=self.get_display()
        if current=="" or current==self.op_symbol:
            return

        try:
            # متن نمایشگر را به عدد تبدیل می کند
            num=float(current)
            # علامت عدد را معکوس می کند
            num=-num

            if num.is_integer():
                # اگر عدد صحیح باشد، بدون 0. نمایش می دهد
                self.set_display(str(int(num)))
            else:
                # در غیر این صورت مقدار اعشاری را نمایش می دهد
                self.set_display(str(num))
        except:
            return

    def equal(self):
        if self.error_state or self.op is None:
            return
        current=self.get_display()
        if self.waiting_second and current==self.op_symbol:
            return
        try:
            b=float(current)
        except:
            return self.display_error("Invalid Input")

        try:
            if self.op=="+":
                result=self.number1+b
            elif self.op=="-":
                result=self.number1-b
            elif self.op=="*":
                result=self.number1*b
            elif self.op=="/":
                if b==0:
                    return self.display_error("Error: Cannot divide by zero.")
                result=self.number1/b


            elif self.op=="^":

                a=self.number1
                try:
                    b=float(current)  # ورودی دوم از نمایشگر

                except:
                    # اگر ورودی دوم قابل تبدیل به عدد نباشد
                    return self.display_error("Invalid Input")

                # حالت غیرممکن در اعداد حقیقی
                # اگر پایه منفی باشد و توان عدد صحیح نباشد،
                # نتیجه در ℝ تعریف ندارد، مثلاً ((0.5)^4-)
                if a<0 and not float(b).is_integer():
                    self.set_display(f"({a}) ^ ({b}) = undefined in ℝ")
                    self.op=None
                    self.number1=None
                    self.waiting_second=False
                    self.op_symbol=""
                    return

                # حالت معتبر: توان‌گیری معمولی در اعداد حقیقی
                result=a**b

            elif self.op=="log":
                if self.number1<=0 or b<=0 or b==1:
                    return self.display_error("Error: Invalid logarithm input. Number > 0, base > 0, and base ≠ 1.")
                result=math.log(self.number1, b)

            elif self.op=="comb":
                if int(self.number1)!=self.number1 or int(b)!=b:
                    return self.display_error("Error: n and k must be non-negative integers, and k cannot be greater than n.")

                n, k=int(self.number1), int(b)
                if k>n or n<0 or k<0:
                    return self.display_error("Error: n and k must be non-negative integers, and k cannot be greater than n.")
                result=math.comb(n, k)

            elif self.op=="perm":
                if int(self.number1)!=self.number1 or int(b)!=b:
                    return self.display_error("Error: n and k must be non-negative integers, and k cannot be greater than n.")

                n, k=int(self.number1), int(b)
                if k>n or n<0 or k<0:
                    return self.display_error("Error: n and k must be non-negative integers, and k cannot be greater than n.")
                result=math.factorial(n)//math.factorial(n-k)
            else:
                return self.display_error("Invalid Input")

        except Exception:
            return self.display_error("Invalid Input")

        self.display_result(result)

    def single_op(self, name):
        if self.error_state:
            return
        current=self.get_display()
        if current=="" or (self.waiting_second and current==self.op_symbol):
            return
        try:
            y=float(current)
        except:
            return self.display_error("Invalid Input")

        try:
            if name=="sqrt":
                if y<0:
                    return self.display_error("Error: Square root is only defined for non-negative numbers.")
                result=math.sqrt(y)

            elif name=="cubert":
                result=math.copysign(abs(y)**(1/3), y)

            elif name=="fact":
                if y<0 or int(y) != y:
                    return self.display_error("Error: Factorial is only defined for non-negative integers.")
                result=math.factorial(int(y))

            elif name=="percent":
                result=y/100.0
            else:
                return self.display_error("Invalid Input")

        except:
            return self.display_error("Invalid Input")

        self.display_result(result)
        self.disable_all_except([self.btn_equal, self.btn_c, self.btn_ca])

    def display_result(self, val):
        # این خط باعث می‌شود زمانی که به عنوان مثال
        # 2+3 شود 5.0، بصورت 5 نمایش دهد
        if isinstance(val, float) and val.is_integer():
            txt=str(int(val))
        else:
            txt=f"{val:.10g}"
        self.set_display(txt)
        self.op=None
        self.number1=None
        self.waiting_second=False
        self.op_symbol=""
        self.error_state=False
        self.enable_all_buttons()

    def display_error(self, text):
        self.set_display(text)
        self.op=None
        self.number1=None
        self.waiting_second=False
        self.op_symbol=""
        self.error_state=True
        self.disable_all_except([self.btn_c, self.btn_ca])

    def enable_all_buttons(self):
        for b in self.all_buttons:
            b.config(state="normal")
        self.error_state=False

    def disable_all_except(self, allowed_buttons):
        for b in self.all_buttons:
            b.config(state="disabled")
        for b in allowed_buttons:
            b.config(state="normal")
        self.error_state=True

    def create_widgets(self):
        self.display=tkinter.Entry(self, font=("Arial", 20), bd=0, justify="left", relief="groove", bg="white", disabledforeground="black",  state="disabled")
        self.btn0=tkinter.Button(self, text="0", font=("Arial" ,16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("0"))
        self.btn1=tkinter.Button(self, text="1", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("1"))
        self.btn2=tkinter.Button(self, text="2", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("2"))
        self.btn3=tkinter.Button(self, text="3", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("3"))
        self.btn4=tkinter.Button(self, text="4", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda: self.show_number("4"))
        self.btn5=tkinter.Button(self, text="5", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda: self.show_number("5"))
        self.btn6=tkinter.Button(self, text="6", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda: self.show_number("6"))
        self.btn7=tkinter.Button(self, text="7", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("7"))
        self.btn8=tkinter.Button(self, text="8", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("8"))
        self.btn9=tkinter.Button(self, text="9", font=("Arial", 16), bd=1, relief="solid", bg="#e6f2ff", activebackground="#9fd6ff", fg="#000", command=lambda:self.show_number("9"))


        self.btn_dot=tkinter.Button(self, text=".", font=("Arial", 17, "bold"), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda:self.show_number("."))
        self.btn_sign=tkinter.Button(self,text="±",font=("Arial", 16), bd=1, relief="solid",bg="#3B82F6", activebackground="#2563EB", fg="#fff", command=self.toggle_sign)

        self.btn_pow=tkinter.Button(self, text="xʸ", font=("Arial", 16), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("^"))
        self.btn_add=tkinter.Button(self, text="+", font=("Arial", 17), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("+"))
        self.btn_sub=tkinter.Button(self, text="-", font=("Arial", 17), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("-"))
        self.btn_mul=tkinter.Button(self, text="×", font=("Arial", 17), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("*"))
        self.btn_div=tkinter.Button(self, text="÷", font=("Arial", 17), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("/"))
        self.btn_log=tkinter.Button(self, text="log", font=("Arial", 14), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("log"))
        self.btn_comb=tkinter.Button(self, text="comb", font=("Arial", 14), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("comb"))
        self.btn_perm=tkinter.Button(self, text="perm", font=("Arial", 14), bd=1, relief="solid", bg="#ff9a2e", activebackground="#ff8500", fg="#fff", command=lambda: self.set_operator("perm"))

        self.btn_fact=tkinter.Button(self, text="!", font=("Arial", 16),bd=1,relief="solid", bg="#8A2BE2", activebackground="#7118c6", fg="#fff", command=lambda:self.single_op("fact"))
        self.btn_percent=tkinter.Button(self, text="%", font=("Arial", 14),bd=1, relief="solid", bg="#20B2AA", activebackground="#169688", fg="#fff", command=lambda:self.single_op("percent"))
        self.btn_cubert=tkinter.Button(self, text="3√", font=("Arial", 16),bd=1, relief="solid", bg="#2ECC71", activebackground="#27b85f", fg="#fff", command=lambda:self.single_op("cubert"))
        self.btn_sqrt=tkinter.Button(self, text="√", font=("Arial", 16),bd=1, relief="solid", bg="#FFD54F", activebackground="#ffcb2b", fg="#000", command=lambda:self.single_op("sqrt"))

        self.btn_c=tkinter.Button(self, text="C", font=("Arial", 14), bd=1, relief="solid", bg="#d93b3b",activebackground="#b82b2b", fg="#fff", command=self.clear)
        self.btn_ca=tkinter.Button(self, text="CA", font=("Arial", 14), bd=1, relief="solid", bg="#d93b3b",activebackground="#b82b2b", fg="#fff", command=self.clear_all)
        self.btn_equal=tkinter.Button(self, text="=", font=("Arial", 16), bd=1, relief="solid", bg="#d93b3b",activebackground="#b82b2b", fg="#fff", command=self.equal)

        self.all_buttons=[self.btn7,self.btn8,self.btn9,self.btn4,self.btn5,self.btn6,
                          self.btn1,self.btn2,self.btn3,self.btn0,self.btn_dot,
                          self.btn_sign, self.btn_fact,self.btn_percent,self.btn_cubert,
                          self.btn_sqrt,self.btn_pow,self.btn_add, self.btn_sub,self.btn_mul,
                          self.btn_div, self.btn_log,self.btn_comb,self.btn_perm,
                          self.btn_c,self.btn_ca,self.btn_equal]

    def locate_widgets(self):
            # ستون‌های 0 تا 6 رو طوری تنظیم می‌کند
            # که زمان تغییر اندازه‌ی پنجره، هر ستون به اندازه‌ی مساوی کش بیاد
            for i in range(7):
                self.columnconfigure(i, weight=1)

            # ردیف‌های شماره 0 تا 4 هم مثل ستون‌ها
            # به صورت مساوی فضای عمودی پنجره رو تقسیم می‌کند
            for j in range(5):
                self.rowconfigure(j, weight=1)

            self.display.grid(row=0, column=0, columnspan=7, padx=10, pady=10, sticky="ew")

            self.btn7.grid(row=1, column=0, sticky="nsew")
            self.btn8.grid(row=1, column=1, sticky="nsew")
            self.btn9.grid(row=1, column=2, sticky="nsew")
            self.btn_cubert.grid(row=1, column=3, sticky="nsew")
            self.btn_sqrt.grid(row=1, column=4, sticky="nsew")
            self.btn_c.grid(row=1, column=5, sticky="nsew")
            self.btn_ca.grid(row=1, column=6, sticky="nsew")

            self.btn4.grid(row=2, column=0, sticky="nsew")
            self.btn5.grid(row=2, column=1, sticky="nsew")
            self.btn6.grid(row=2, column=2, sticky="nsew")
            self.btn_add.grid(row=2, column=3, sticky="nsew")
            self.btn_sub.grid(row=2, column=4, sticky="nsew")
            self.btn_log.grid(row=2, column=5, sticky="nsew")
            self.btn_pow.grid(row=2, column=6, sticky="nsew")

            self.btn1.grid(row=3, column=0, sticky="nsew")
            self.btn2.grid(row=3, column=1, sticky="nsew")
            self.btn3.grid(row=3, column=2, sticky="nsew")
            self.btn_mul.grid(row=3, column=3, sticky="nsew")
            self.btn_div.grid(row=3, column=4, sticky="nsew")
            self.btn_comb.grid(row=3, column=5, sticky="nsew")
            self.btn_perm.grid(row=3, column=6, sticky="nsew")

            self.btn_sign.grid(row=4, column=0, sticky="nsew")
            self.btn0.grid(row=4, column=1, sticky="nsew")
            self.btn_dot.grid(row=4, column=2, sticky="nsew")
            self.btn_fact.grid(row=4, column=3, sticky="nsew")
            self.btn_percent.grid(row=4, column=4, sticky="nsew")
            self.btn_equal.grid(row=4, column=5, columnspan=2, sticky="nsew")

example_program=Calculator()
