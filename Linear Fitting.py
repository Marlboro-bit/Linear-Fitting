import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import pandas as pd
from sklearn.metrics import r2_score
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import warnings
warnings.filterwarnings('ignore')

class LinearCalibration:
    def __init__(self):
        self.a = None  # 斜率
        self.b = None  # 截距
        self.r_squared = None  # 决定系数
        self.std_error = None  # 标准误差
        
    def fit(self, true_values, measured_values):
        """
        进行一次线性拟合
        按照Excel表格中的公式: z = ax + b
        true_values: 真值 (z)
        measured_values: 实测值 (x)
        """
        self.true_values = np.array(true_values)
        self.measured_values = np.array(measured_values)
        self.n = len(true_values)  # 数据点数量
        
        # 按照Excel表格计算平均值
        self.z_mean = np.mean(self.true_values)  # 真值平均值 (Excel中的y平均值)
        self.x_mean = np.mean(self.measured_values)  # 实测值平均值
        
        # 计算偏差: δx = x_mean - x_i, δz = z_mean - z_i (Excel中的δy)
        delta_x = self.x_mean - self.measured_values  # Excel中的δx列
        delta_z = self.z_mean - self.true_values  # Excel中的δy列
        
        # 计算乘积: δx * δz 和 δx * δx
        delta_x_delta_z = delta_x * delta_z
        delta_x_squared = delta_x * delta_x
        
        # 求和
        sum_delta_x_delta_z = np.sum(delta_x_delta_z)
        sum_delta_x_squared = np.sum(delta_x_squared)
        
        # 计算斜率a和截距b (按照Excel公式)
        self.a = sum_delta_x_delta_z / sum_delta_x_squared
        self.b = self.z_mean - self.a * self.x_mean
        
        # 计算统计指标
        self.calculate_statistics()
        
        return self.a, self.b
    
    def calculate_statistics(self):
        """计算统计指标"""
        # 预测值 (校准后的值)
        predicted = self.predict(self.measured_values)
        
        # 决定系数 R²
        self.r_squared = r2_score(self.true_values, predicted)
        
        # 残差
        residuals = self.true_values - predicted
        
        # 标准误差
        self.std_error = np.std(residuals, ddof=2)
        
        # 相关系数
        self.correlation = np.corrcoef(self.measured_values, self.true_values)[0, 1]
        
        # 计算修正前后的误差
        self.original_errors = self.true_values - self.measured_values
        self.calibrated_values = self.predict(self.measured_values)
        self.calibrated_errors = self.true_values - self.calibrated_values
        
        # 计算中间值
        delta_x = self.x_mean - self.measured_values
        delta_z = self.z_mean - self.true_values
        self.delta_x_delta_z = delta_x * delta_z
        self.delta_x_squared = delta_x * delta_x
        
        # 汇总值
        self.sum_delta_x_delta_z = np.sum(self.delta_x_delta_z)
        self.sum_delta_x_squared = np.sum(self.delta_x_squared)
    
    def predict(self, x):
        """使用拟合公式进行预测: z = ax + b"""
        return self.a * np.array(x) + self.b
    
    def get_results_text(self):
        """获取详细的拟合结果文本"""
        result_text = ""
        result_text += "=" * 70 + "\n"
        result_text += "LINEAR CALIBRATION RESULTS\n"
        result_text += "=" * 70 + "\n\n"
        
        # 数据统计信息
        result_text += "DATA INFORMATION:\n"
        result_text += f"Number of data points: {self.n}\n"
        result_text += f"True values mean (z̄): {self.z_mean:.6f}\n"
        result_text += f"Measured values mean (x̄): {self.x_mean:.6f}\n\n"
        
        # 校准公式和参数
        result_text += "CALIBRATION FORMULA:\n"
        result_text += f"z = {self.a:.6f} * x + {self.b:.6f}\n\n"
        
        result_text += "CALIBRATION PARAMETERS:\n"
        result_text += f"Slope (a): {self.a:.6f}\n"
        result_text += f"Intercept (b): {self.b:.6f}\n\n"
        
        # 统计指标
        result_text += "STATISTICAL METRICS:\n"
        result_text += f"R-squared (R²): {self.r_squared:.6f}\n"
        result_text += f"Correlation coefficient: {self.correlation:.6f}\n"
        result_text += f"Standard error: {self.std_error:.6f}\n\n"
        
        # 误差分析
        result_text += "ERROR ANALYSIS:\n"
        result_text += f"Mean error before calibration: {np.mean(self.original_errors):.6f}\n"
        result_text += f"Std deviation before calibration: {np.std(self.original_errors, ddof=1):.6f}\n"
        result_text += f"Mean error after calibration: {np.mean(self.calibrated_errors):.6f}\n"
        result_text += f"Std deviation after calibration: {np.std(self.calibrated_errors, ddof=1):.6f}\n"
        
        improvement_rate = ((np.std(self.original_errors, ddof=1) - np.std(self.calibrated_errors, ddof=1)) / 
                          np.std(self.original_errors, ddof=1) * 100)
        result_text += f"Error improvement rate: {improvement_rate:.2f}%\n\n"
        
        # 详细数据表格
        result_text += "DETAILED DATA TABLE (Excel Calculation Format):\n"
        result_text += "-" * 110 + "\n"
        result_text += f"{'Index':<6} {'True(z)':<12} {'Measured(x)':<12} {'δx':<12} {'δz':<12} "
        result_text += f"{'δx*δz':<15} {'δx²':<12} {'Calibrated':<15} {'Error Before':<15} {'Error After':<15}\n"
        result_text += "-" * 110 + "\n"
        
        for i in range(self.n):
            result_text += (f"{i+1:<6} {self.true_values[i]:<12.3f} {self.measured_values[i]:<12.3f} "
                          f"{self.x_mean - self.measured_values[i]:<12.3f} {self.z_mean - self.true_values[i]:<12.3f} "
                          f"{self.delta_x_delta_z[i]:<15.3f} {self.delta_x_squared[i]:<12.3f} "
                          f"{self.calibrated_values[i]:<15.3f} {self.original_errors[i]:<15.3f} "
                          f"{self.calibrated_errors[i]:<15.3f}\n")
        
        # 汇总行
        result_text += "-" * 110 + "\n"
        result_text += f"{'SUM':<54} {self.sum_delta_x_delta_z:<15.3f} {self.sum_delta_x_squared:<12.3f}\n"
        result_text += f"{'MEAN':<54} {self.sum_delta_x_delta_z/self.n:<15.3f} {self.sum_delta_x_squared/self.n:<12.3f}\n\n"
        
        # 计算过程说明
        result_text += "CALCULATION PROCESS (Excel Steps):\n"
        result_text += "=" * 70 + "\n"
        result_text += "Step 1: Calculate mean values of True(z) and Measured(x) - z̄ and x̄\n"
        result_text += "Step 2: Calculate δx = x̄ - x_i and δz = z̄ - z_i for each point\n"
        result_text += "Step 3: Calculate δx*δz and δx² for each point\n"
        result_text += "Step 4: Sum δx*δz and δx² columns\n"
        result_text += f"Step 5: Calculate a = Σ(δx*δz) / Σ(δx²) = {self.sum_delta_x_delta_z:.3f} / {self.sum_delta_x_squared:.3f} = {self.a:.6f}\n"
        result_text += f"Step 6: Calculate b = z̄ - a * x̄ = {self.z_mean:.3f} - {self.a:.6f} * {self.x_mean:.3f} = {self.b:.6f}\n"
        result_text += "Step 7: Apply calibration formula: z = a*x + b\n"
        
        return result_text
    
    def create_plot_figure(self):
        """创建单个图表 - Linear Calibration Results"""
        fig = Figure(figsize=(10, 7))
        ax = fig.add_subplot(111)
        
        # 数据点范围用于绘制拟合直线
        x_range = np.linspace(min(self.measured_values) * 0.9, 
                             max(self.measured_values) * 1.1, 100)
        z_pred_range = self.predict(x_range)
        
        # 散点图与拟合直线
        ax.scatter(self.measured_values, self.true_values, 
                   alpha=0.7, s=100, label=f'Original data points (n={self.n})', 
                   color='blue', edgecolors='black', linewidth=1)
        ax.plot(x_range, z_pred_range, 'r-', linewidth=2.5,
                label=f'Fitted line: z = {self.a:.4f}x + {self.b:.4f}')
        ax.plot([min(self.true_values), max(self.true_values)], 
                [min(self.true_values), max(self.true_values)], 
                'g--', alpha=0.5, label='Ideal line z=x')
        
        # 标记数据点
        for i, (x, z) in enumerate(zip(self.measured_values, self.true_values)):
            ax.annotate(f'({x:.0f}, {z:.0f})', (x, z), 
                       textcoords="offset points", xytext=(8, 8), 
                       ha='left', fontsize=9, fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.3))
        
        ax.set_xlabel('Measured Values (x)', fontsize=12, fontweight='bold')
        ax.set_ylabel('True Values (z)', fontsize=12, fontweight='bold')
        ax.set_title(f'Linear Calibration Results (n={self.n} data points)', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # 添加统计信息文本框
        stats_text = (f'R² = {self.r_squared:.4f}\n'
                     f'z̄ = {self.z_mean:.1f}\n'
                     f'x̄ = {self.x_mean:.1f}\n'
                     f'a = {self.a:.4f}\n'
                     f'b = {self.b:.4f}\n'
                     f'Error Improvement: {((np.std(self.original_errors, ddof=1) - np.std(self.calibrated_errors, ddof=1))/np.std(self.original_errors, ddof=1)*100):.1f}%')
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', 
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7, edgecolor='blue'))
        
        fig.tight_layout()
        return fig


class CalibrationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Linear Fitting Calibration Tool for Row Spacing of Corn Planter")
        self.root.geometry("1300x800")
        
        # 设置图标和样式
        try:
            self.root.iconbitmap('calibration_icon.ico')
        except:
            pass
        
        # 初始化校准器
        self.calibrator = LinearCalibration()
        
        # 存储公式显示标签，以便更新
        self.formula_label = None
        
        # 存储图表相关组件
        self.canvas = None
        self.toolbar = None
        
        # 创建GUI组件
        self.create_widgets()
        
        # 加载示例数据
        self.load_example_data()
    
    def create_widgets(self):
        """创建GUI组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # 上部框架 - 输入和控制
        top_frame = ttk.Frame(main_frame)
        top_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        top_frame.columnconfigure(0, weight=1)
        
        # 标题
        title_label = ttk.Label(top_frame, text="Linear Fitting Calibration Tool for Row Spacing of Corn Planter", 
                               font=('Arial', 18, 'bold'), foreground='navy')
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # 输入区域框架
        input_frame = ttk.LabelFrame(top_frame, text="Input Data", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(3, weight=1)
        
        # 输入区域标签
        ttk.Label(input_frame, text="True Values (z):", font=('Arial', 11)).grid(
            row=0, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Label(input_frame, text="Measured Values (x):", font=('Arial', 11)).grid(
            row=0, column=2, sticky=tk.W, padx=(20, 10))
        
        # 真值输入框
        self.true_values_entry = tk.Text(input_frame, height=5, width=30, 
                                        font=('Courier', 10), relief=tk.SUNKEN, 
                                        borderwidth=2)
        self.true_values_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), 
                                   padx=(0, 20), pady=5)
        
        # 测量值输入框
        self.measured_values_entry = tk.Text(input_frame, height=5, width=30, 
                                            font=('Courier', 10), relief=tk.SUNKEN, 
                                            borderwidth=2)
        self.measured_values_entry.grid(row=1, column=2, columnspan=2, sticky=(tk.W, tk.E), 
                                       pady=5)
        
        # 数据点数量显示
        self.data_count_label = ttk.Label(input_frame, text="Data points: 0", 
                                         font=('Arial', 10, 'italic'))
        self.data_count_label.grid(row=2, column=0, columnspan=4, pady=(5, 0))
        
        # 输入格式提示
        format_label = ttk.Label(input_frame, 
                                text="Enter values separated by commas, spaces, or new lines\nExample: 250, 166, 125, 100, 83",
                                font=('Arial', 9))
        format_label.grid(row=3, column=0, columnspan=4, pady=(10, 0))
        
        # 按钮框架
        button_frame = ttk.Frame(top_frame)
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 操作按钮
        ttk.Button(button_frame, text="Run Calibration", 
                  command=self.run_calibration, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Load Example Data", 
                  command=self.load_example_data, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Clear All", 
                  command=self.clear_all, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Save Results", 
                  command=self.save_results, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Exit", 
                  command=self.root.quit, width=15).pack(side=tk.LEFT)
        
        # 公式显示框架 - 突出显示拟合公式
        self.formula_frame = ttk.LabelFrame(top_frame, text="Calibration Formula", padding="10")
        self.formula_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 初始公式显示
        self.formula_label = ttk.Label(self.formula_frame, 
                                      text="z = a * x + b  (Run calibration to calculate coefficients)",
                                      font=('Arial', 12, 'bold'),
                                      foreground='red',
                                      anchor=tk.CENTER)
        self.formula_label.pack(fill=tk.X, expand=True)
        
        # 下部框架 - 结果和图表
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.rowconfigure(0, weight=1)
        
        # 创建笔记本控件（标签页）
        self.notebook = ttk.Notebook(bottom_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 结果文本标签页 - 使用ScrolledText控件
        self.results_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.results_tab, text="Calibration Results")
        self.results_tab.columnconfigure(0, weight=1)
        self.results_tab.rowconfigure(0, weight=1)
        
        # 使用ScrolledText控件替代Text+Scrollbar
        self.results_text = scrolledtext.ScrolledText(
            self.results_tab, wrap=tk.WORD, font=('Courier New', 9),
            width=100, height=25, relief=tk.SUNKEN, borderwidth=2)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # 图表标签页 - 简化版，不添加复杂滚动条
        self.plots_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.plots_tab, text="Linear Calibration Plot")
        self.plots_tab.columnconfigure(0, weight=1)
        self.plots_tab.rowconfigure(0, weight=1)
        
        # 预测标签页
        self.prediction_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.prediction_tab, text="Prediction")
        self.prediction_tab.columnconfigure(0, weight=1)
        self.prediction_tab.rowconfigure(2, weight=1)
        
        # 预测输入区域
        prediction_frame = ttk.Frame(self.prediction_tab)
        prediction_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(10, 5), padx=10)
        prediction_frame.columnconfigure(1, weight=1)
        
        ttk.Label(prediction_frame, text="Enter measured values (x) to predict true values (z):").grid(
            row=0, column=0, sticky=tk.W)
        
        self.prediction_entry = ttk.Entry(prediction_frame, width=50)
        self.prediction_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        
        ttk.Button(self.prediction_tab, text="Predict", 
                  command=self.make_predictions, width=15).grid(
                      row=1, column=0, sticky=tk.W, pady=(5, 10), padx=10)
        
        # 预测结果文本框 - 使用ScrolledText
        self.prediction_text = scrolledtext.ScrolledText(
            self.prediction_tab, wrap=tk.WORD, font=('Courier New', 9),
            height=15, relief=tk.SUNKEN, borderwidth=2)
        self.prediction_text.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), 
                                 padx=10, pady=(0, 10))
        
        # 绑定输入事件以更新数据点数量
        self.true_values_entry.bind('<KeyRelease>', self.update_data_count)
        self.measured_values_entry.bind('<KeyRelease>', self.update_data_count)
    
    def parse_input(self, text_widget):
        """解析输入文本为数值列表"""
        text = text_widget.get("1.0", tk.END).strip()
        if not text:
            return []
        
        # 替换换行符和多个空格为逗号
        import re
        text = re.sub(r'[\n\s]+', ',', text)
        
        # 分割并转换为浮点数
        try:
            values = [float(x.strip()) for x in text.split(',') if x.strip()]
            return values
        except ValueError:
            return None
    
    def update_data_count(self, event=None):
        """更新数据点数量显示"""
        true_values = self.parse_input(self.true_values_entry)
        measured_values = self.parse_input(self.measured_values_entry)
        
        if true_values is not None and measured_values is not None:
            count = min(len(true_values), len(measured_values))
            self.data_count_label.config(text=f"Data points: {count}")
        else:
            self.data_count_label.config(text="Data points: 0")
    
    def load_example_data(self):
        """加载示例数据 (玉米播种机电机转速数据)"""
        true_values = [250, 166, 125, 100, 83]  # 真值 z
        measured_values = [227, 129, 80, 60, 44]  # 实测值 x
        
        # 清空并插入示例数据
        self.true_values_entry.delete("1.0", tk.END)
        self.true_values_entry.insert("1.0", ", ".join(map(str, true_values)))
        
        self.measured_values_entry.delete("1.0", tk.END)
        self.measured_values_entry.insert("1.0", ", ".join(map(str, measured_values)))
        
        # 更新数据点数量
        self.update_data_count()
        
        # 清空结果区域
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert("1.0", "Example data loaded (Corn Seeder Motor Speed).\nClick 'Run Calibration' to analyze.")
    
    def clear_all(self):
        """清空所有输入和结果"""
        self.true_values_entry.delete("1.0", tk.END)
        self.measured_values_entry.delete("1.0", tk.END)
        self.results_text.delete("1.0", tk.END)
        self.prediction_entry.delete(0, tk.END)
        self.prediction_text.delete("1.0", tk.END)
        self.data_count_label.config(text="Data points: 0")
        
        # 重置公式显示
        self.formula_label.config(text="z = a * x + b  (Run calibration to calculate coefficients)")
        
        # 清除图表
        self.clear_plot()
    
    def clear_plot(self):
        """清除图表"""
        # 清除旧的图表组件
        if self.toolbar:
            self.toolbar.destroy()
            self.toolbar = None
        
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        
        # 清除图表标签页中的所有组件
        for widget in self.plots_tab.winfo_children():
            widget.destroy()
    
    def save_results(self):
        """保存结果到文件"""
        from tkinter import filedialog
        
        if self.calibrator.a is None:
            messagebox.showerror("No Data", "Please run calibration first to save results.")
            return
        
        # 打开文件保存对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="calibration_results.txt"
        )
        
        if file_path:
            try:
                # 获取结果文本
                results_text = self.calibrator.get_results_text()
                
                # 写入文件
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(results_text)
                
                messagebox.showinfo("Success", f"Results saved to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file:\n{str(e)}")
    
    def run_calibration(self):
        """执行校准计算"""
        # 禁用按钮防止重复点击
        self.root.config(cursor="wait")
        self.root.update_idletasks()
        
        try:
            # 获取输入数据
            true_values = self.parse_input(self.true_values_entry)
            measured_values = self.parse_input(self.measured_values_entry)
            
            # 验证输入
            if true_values is None or measured_values is None:
                messagebox.showerror("Input Error", "Please enter valid numbers only (no text or special characters).")
                return
            
            if not true_values or not measured_values:
                messagebox.showerror("Input Error", "Please enter values in both fields.")
                return
            
            if len(true_values) != len(measured_values):
                messagebox.showerror("Input Error", 
                                   f"Number of true values ({len(true_values)}) must equal number of measured values ({len(measured_values)}).")
                return
            
            if len(true_values) < 2:
                messagebox.showerror("Input Error", "At least 2 data points are required for calibration.")
                return
            
            # 执行拟合 (按照Excel公式)
            a, b = self.calibrator.fit(true_values, measured_values)
            
            # 更新公式显示 - 突出显示拟合公式
            formula_text = f"z = {a:.6f} * x + {b:.6f}"
            self.formula_label.config(text=formula_text)
            
            # 显示结果
            results_text = self.calibrator.get_results_text()
            self.results_text.delete("1.0", tk.END)
            self.results_text.insert("1.0", results_text)
            
            # 更新预测标签页中的公式显示
            self.prediction_entry.delete(0, tk.END)
            self.prediction_text.delete("1.0", tk.END)
            self.prediction_text.insert("1.0", 
                f"CALIBRATION FORMULA:\n"
                f"z = {a:.6f} * x + {b:.6f}\n\n"
                f"DATA POINTS: {len(true_values)}\n"
                f"Enter measured values (x) in the input box above and click 'Predict'.\n\n"
                f"Example: 200, 150, 100, 50")
            
            # 绘制图表
            self.plot_results()
            
            # 自动切换到结果标签页
            self.notebook.select(self.results_tab)
            
        except Exception as e:
            messagebox.showerror("Calculation Error", f"An error occurred during calibration:\n{str(e)}")
        
        finally:
            # 恢复按钮状态
            self.root.config(cursor="")
    
    def plot_results(self):
        """绘制结果图表"""
        # 清除旧的图表
        self.clear_plot()
        
        # 创建新图表
        fig = self.calibrator.create_plot_figure()
        
        # 将图表嵌入到Tkinter中
        self.canvas = FigureCanvasTkAgg(fig, master=self.plots_tab)
        self.canvas.draw()
        
        # 添加工具栏
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plots_tab)
        self.toolbar.update()
        
        # 使用pack布局
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def make_predictions(self):
        """使用拟合公式进行预测"""
        if self.calibrator.a is None:
            messagebox.showerror("No Model", "Please run calibration first.")
            return
        
        # 获取预测输入
        input_text = self.prediction_entry.get().strip()
        if not input_text:
            messagebox.showerror("Input Error", "Please enter values to predict.")
            return
        
        try:
            # 解析输入
            values = [float(x.strip()) for x in input_text.split(',') if x.strip()]
            
            # 进行预测
            predictions = self.calibrator.predict(values)
            
            # 显示预测结果
            result_text = f"CALIBRATION FORMULA:\n"
            result_text += f"z = {self.calibrator.a:.6f} * x + {self.calibrator.b:.6f}\n\n"
            
            result_text += "PREDICTION RESULTS:\n"
            result_text += "=" * 50 + "\n"
            result_text += f"{'Measured (x)':<20} {'Predicted True Value (z)':<25} {'Error (z-x)':<15}\n"
            result_text += "-" * 60 + "\n"
            
            for x, z in zip(values, predictions):
                error = z - x
                result_text += f"{x:<20.3f} {z:<25.3f} {error:<15.3f}\n"
            
            # 添加统计信息
            result_text += "\nPREDICTION STATISTICS:\n"
            result_text += f"Number of predictions: {len(values)}\n"
            result_text += f"Min predicted value: {min(predictions):.3f}\n"
            result_text += f"Max predicted value: {max(predictions):.3f}\n"
            result_text += f"Mean predicted value: {np.mean(predictions):.3f}\n"
            
            self.prediction_text.delete("1.0", tk.END)
            self.prediction_text.insert("1.0", result_text)
            
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers only.")


def main():
    """主函数"""
    root = tk.Tk()
    app = CalibrationGUI(root)
    
    # 设置窗口居中
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()


if __name__ == "__main__":
    main()