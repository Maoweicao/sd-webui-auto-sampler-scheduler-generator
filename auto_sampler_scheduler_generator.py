import os
import time
import locale
import gradio as gr
from PIL import Image, ImageDraw, ImageFont
from modules import scripts, shared, sd_samplers
from modules.processing import process_images, Processed
from modules.shared import opts, state
from modules.images import save_image
from dataclasses import dataclass

# 多语言支持类
class LocalizedText:
    def __init__(self):
        # 检测系统语言
        try:
            system_locale = locale.getdefaultlocale()[0]
            if system_locale and 'zh' in system_locale.lower():
                self.language = 'zh'
            else:
                self.language = 'en'
        except:
            self.language = 'en'  # 默认英文
        
        # 多语言文本字典
        self.texts = {
            'zh': {
                'title': '自动遍历采样器调度器',
                'description': '自动遍历所有可用的采样方法和调度类型，使用当前界面配置生成图像',
                'sampler_status': '采样器调度器状态',
                'samplers_detected': '检测到 {} 个采样器\n检测到 {} 个调度器\n总组合: {} 个',
                'no_samplers_found': '未找到任何可用的采样器',
                'sampler_scheduler_detected': '采样器: {}\n调度器: {}',
                'enable_composite_label': '启用合成结果图片',
                'enable_composite_info': '将多个采样器组合的生成结果合成为一张图片，并在下方标注采样器名称',
                'composite_frequency_label': '合成频率（每N个组合）',
                'composite_frequency_info': '每生成几个采样器组合后合成一次结果图片',
                'pause_duration_label': '组合间暂停时间（秒）',
                'pause_duration_info': '每个采样器组合生成完成后的暂停时间，0表示不暂停',
                'processing_combination': '正在处理组合 {}/{}: {} + {}',
                'sampler_loaded': '[自动遍历采样器脚本] 已设置采样器: {} + 调度器: {}',
                'sampler_error': '[自动遍历采样器脚本] 使用采样器组合 {} + {} 生成时出错: {}',
                'generating_text': '采样器 {} + {} - 正在生成 (总进度: {}/{})',
                'creating_composite': '[自动遍历采样器脚本] 创建合成图片，包含{}个组合结果',
                'composite_status': '正在创建合成图片...（包含{}个组合）',
                'composite_created': '[自动遍历采样器脚本] 合成图片创建并保存成功: {}',
                'creating_final_composite': '[自动遍历采样器脚本] 创建最终合成图片，包含{}个剩余组合结果',
                'creating_final_status': '正在创建最终合成图片...',
                'final_composite_created': '[自动遍历采样器脚本] 最终合成图片创建并保存成功: {}',
                'creating_complete_composite': '[自动遍历采样器脚本] 创建完整合成图片，包含所有{}个组合结果',
                'creating_complete_status': '正在创建完整合成图片...（包含所有组合）',
                'complete_composite_created': '[自动遍历采样器脚本] 完整合成图片创建并保存成功: {}',
                'pausing': '[自动遍历采样器脚本] 暂停 {} 秒后继续下一个组合...',
                'pause_status': '组合 {} + {} 完成，暂停中... 剩余: {} 秒 ({}/{})',
                'pause_ended': '暂停结束，准备加载下一个组合...',
                'processing_complete': '处理完成！共生成 {} 张图片',
                'original_sampler_restored': '[自动遍历采样器脚本] 已恢复原始采样器: {} + 调度器: {}',
                'composite_image_prefix': 'composite_{}combinations_',
                'final_composite_prefix': 'final_composite_{}combinations',
                'complete_composite_prefix': 'complete_composite_{}combinations_all',
                'composite_info_text': '合成图片 - 包含采样器组合: {}',
                'final_composite_info_text': '最终合成图片 - 包含采样器组合: {}',
                'complete_composite_info_text': '完整合成图片 - 包含所有{}个采样器组合: {}',
                'force_stop_label': '强制中止',
                'force_stop_info': '立即中止当前生成过程',
                'force_skip_label': '强制跳过当前组合',
                'force_skip_info': '跳过当前采样器组合，继续下一个',
                'force_stopped': '[自动遍历采样器脚本] 用户强制中止处理',
                'force_skipped': '[自动遍历采样器脚本] 用户强制跳过当前组合',
                'debug_samplers_found': '[自动遍历采样器脚本] 调试信息 - 找到采样器: {}',
                'debug_schedulers_found': '[自动遍历采样器脚本] 调试信息 - 找到调度器: {}',
                'get_samplers_error': '获取采样器列表时出错: {}',
                'restore_original_label': '生成后恢复原始设置',
                'select_samplers_label': '选择采样器',
                'select_schedulers_label': '选择调度器',
                'select_all_samplers_label': '全选采样器',
                'select_all_schedulers_label': '全选调度器',
                'sampler_selection_info': '选择要参与生成的采样器（至少选择一个）',
                'scheduler_selection_info': '选择要参与生成的调度器（至少选择一个）',
                'no_samplers_selected': '错误：未选择任何采样器',
                'no_schedulers_selected': '错误：未选择任何调度器',
                'selected_combinations': '已选择 {} 个采样器和 {} 个调度器，总共 {} 个组合',
            },
            'en': {
                'title': 'Auto Sampler Scheduler Generator',
                'description': 'Automatically traverse all available sampling methods and scheduler types, generate images using current interface configuration',
                'sampler_status': 'Sampler Scheduler Status',
                'samplers_detected': 'Detected {} samplers\nDetected {} schedulers\nTotal combinations: {}',
                'no_samplers_found': 'No available samplers found',
                'sampler_scheduler_detected': 'Samplers: {}\nSchedulers: {}',
                'enable_composite_label': 'Enable composite result images',
                'enable_composite_info': 'Combine generation results from multiple sampler combinations into one image with sampler names labeled below',
                'composite_frequency_label': 'Composite frequency (every N combinations)',
                'composite_frequency_info': 'Create composite image after every N sampler combinations generated',
                'pause_duration_label': 'Pause duration between combinations (seconds)',
                'pause_duration_info': 'Pause time after each sampler combination generation completes, 0 means no pause',
                'processing_combination': 'Processing combination {}/{}: {} + {}',
                'sampler_loaded': '[Auto Sampler Script] Set sampler: {} + scheduler: {}',
                'sampler_error': '[Auto Sampler Script] Error generating with sampler combination {} + {}: {}',
                'generating_text': 'Sampler {} + {} - Generating (Progress: {}/{})',
                'creating_composite': '[Auto Sampler Script] Creating composite image with {} combination results',
                'composite_status': 'Creating composite image... (Contains {} combinations)',
                'composite_created': '[Auto Sampler Script] Composite image created and saved successfully: {}',
                'creating_final_composite': '[Auto Sampler Script] Creating final composite image with {} remaining combination results',
                'creating_final_status': 'Creating final composite image...',
                'final_composite_created': '[Auto Sampler Script] Final composite image created and saved successfully: {}',
                'creating_complete_composite': '[Auto Sampler Script] Creating complete composite image with all {} combination results',
                'creating_complete_status': 'Creating complete composite image... (Contains all combinations)',
                'complete_composite_created': '[Auto Sampler Script] Complete composite image created and saved successfully: {}',
                'pausing': '[Auto Sampler Script] Pausing {} seconds before next combination...',
                'pause_status': 'Combination {} + {} completed, pausing... Remaining: {} seconds ({}/{})',
                'pause_ended': 'Pause ended, preparing to load next combination...',
                'processing_complete': 'Processing completed! Generated {} images in total',
                'original_sampler_restored': '[Auto Sampler Script] Original sampler restored: {} + scheduler: {}',
                'composite_image_prefix': 'composite_{}combinations_',
                'final_composite_prefix': 'final_composite_{}combinations',
                'complete_composite_prefix': 'complete_composite_{}combinations_all',
                'composite_info_text': 'Composite image - Contains sampler combinations: {}',
                'final_composite_info_text': 'Final composite image - Contains sampler combinations: {}',
                'complete_composite_info_text': 'Complete composite image - Contains all {} sampler combinations: {}',
                'force_stop_label': 'Force Stop',
                'force_stop_info': 'Immediately stop the current generation process',
                'force_skip_label': 'Force Skip Current',
                'force_skip_info': 'Skip current sampler combination and continue to next one',
                'force_stopped': '[Auto Sampler Script] User force stopped processing',
                'force_skipped': '[Auto Sampler Script] User force skipped current combination',
                'debug_samplers_found': '[Auto Sampler Script] Debug info - Found samplers: {}',
                'debug_schedulers_found': '[Auto Sampler Script] Debug info - Found schedulers: {}',
                'get_samplers_error': 'Error getting sampler list: {}',
                'restore_original_label': 'Restore original settings after generation',
                'select_samplers_label': 'Select Samplers',
                'select_schedulers_label': 'Select Schedulers',
                'select_all_samplers_label': 'Select All Samplers',
                'select_all_schedulers_label': 'Select All Schedulers',
                'sampler_selection_info': 'Choose samplers to participate in generation (select at least one)',
                'scheduler_selection_info': 'Choose schedulers to participate in generation (select at least one)',
                'no_samplers_selected': 'Error: No samplers selected',
                'no_schedulers_selected': 'Error: No schedulers selected',
                'selected_combinations': 'Selected {} samplers and {} schedulers, total {} combinations',
            }
        }
    
    def get(self, key, *args):
        """获取本地化文本"""
        text = self.texts.get(self.language, self.texts['en']).get(key, key)
        if args:
            return text.format(*args)
        return text
    
    def get_language(self):
        """获取当前语言"""
        return self.language

class Script(scripts.Script):
    def __init__(self):
        super().__init__()
        self.localized = LocalizedText()
        # 控制变量
        self.force_stop = False
        self.force_skip = False
        # 存储采样器和调度器列表，确保UI和运行时使用相同的列表
        self.available_samplers = []
        self.available_schedulers = []
        # 打印当前使用的语言信息
        print(f"[Auto Sampler Generator] Language detected: {self.localized.get_language()}")
        if self.localized.get_language() == 'zh':
            print("[自动遍历采样器脚本] 已启用中文界面")
        else:
            print("[Auto Sampler Generator] English interface enabled")
    
    def title(self):
        return self.localized.get('title')

    def description(self):
        return self.localized.get('description')

    def show(self, is_img2img):
        return True

    def get_available_samplers(self):
        """获取所有可用的采样器"""
        try:
            samplers = []
            
            # 方法1：尝试使用 sd_samplers.samplers
            if hasattr(sd_samplers, 'samplers') and sd_samplers.samplers:
                samplers = [sampler.name for sampler in sd_samplers.samplers]
                print(self.localized.get('debug_samplers_found', f"{len(samplers)} 个"))
            
            # 方法2：尝试使用 sd_samplers.samplers_for_img2img
            elif hasattr(sd_samplers, 'samplers_for_img2img') and sd_samplers.samplers_for_img2img:
                samplers = [sampler.name for sampler in sd_samplers.samplers_for_img2img]
                print(f"[调试] 从 samplers_for_img2img 获取到 {len(samplers)} 个采样器")
            
            # 方法3：尝试使用 sd_samplers.all_samplers
            elif hasattr(sd_samplers, 'all_samplers') and sd_samplers.all_samplers:
                samplers = [sampler.name for sampler in sd_samplers.all_samplers]
                print(f"[调试] 从 all_samplers 获取到 {len(samplers)} 个采样器")
            
            # 如果仍然没有找到，使用常见的采样器名称作为后备
            if not samplers:
                samplers = [
                    'Euler', 'Euler a', 'LMS', 'Heun', 'DPM2', 'DPM2 a',
                    'DPM++ 2S a', 'DPM++ 2M', 'DPM++ SDE', 'DPM fast',
                    'DPM adaptive', 'LMS Karras', 'DPM2 Karras', 'DPM2 a Karras',
                    'DPM++ 2S a Karras', 'DPM++ 2M Karras', 'DPM++ SDE Karras',
                    'DDIM', 'PLMS'
                ]
                print(f"[调试] 使用后备采样器列表: {len(samplers)} 个")
            
            return samplers
            
        except Exception as e:
            print(f"[调试] 获取采样器列表时出错: {str(e)}")
            return []

    def get_available_schedulers(self):
        """获取所有可用的调度器"""
        try:
            schedulers = []
            
            # 尝试从opts中获取调度器选项
            if hasattr(opts, 'scheduler') and hasattr(opts.scheduler, 'choices'):
                schedulers = opts.scheduler.choices
                print(self.localized.get('debug_schedulers_found', f"{len(schedulers)} 个"))
            
            # 尝试从shared.sd_schedulers获取
            elif hasattr(shared, 'sd_schedulers') and shared.sd_schedulers:
                schedulers = [sch.name for sch in shared.sd_schedulers]
                print(f"[调试] 从 shared.sd_schedulers 获取到 {len(schedulers)} 个调度器")
            
            # 如果仍然没有找到，使用常见的调度器名称作为后备
            if not schedulers:
                schedulers = [
                    'Automatic', 'Uniform', 'Karras', 'Exponential', 'Polyexponential',
                    'SGM Uniform', 'KL Optimal', 'Align Your Steps', 'Simple', 'Normal',
                    'DDIM', 'Beta'
                ]
                print(f"[调试] 使用后备调度器列表: {len(schedulers)} 个")
            
            return schedulers
            
        except Exception as e:
            print(f"[调试] 获取调度器列表时出错: {str(e)}")
            return ['Automatic']  # 至少返回一个默认调度器

    def get_current_sampler_status(self):
        """获取当前采样器和调度器状态，用于刷新按钮"""
        try:
            samplers = self.get_available_samplers()
            schedulers = self.get_available_schedulers()
            
            if samplers and schedulers:
                total_combinations = len(samplers) * len(schedulers)
                status_text = self.localized.get('samplers_detected', len(samplers), len(schedulers), total_combinations)
                
                # 显示当前设置
                current_sampler = getattr(opts, 'sampler_name', 'Unknown') if hasattr(opts, 'sampler_name') else 'Unknown'
                current_scheduler = getattr(opts, 'scheduler', 'Unknown') if hasattr(opts, 'scheduler') else 'Unknown'
                
                status_text += f"\n\n当前设置:\n采样器: {current_sampler}\n调度器: {current_scheduler}"
                
                # 显示前几个采样器和调度器作为示例
                if len(samplers) > 0:
                    sample_samplers = samplers[:5]
                    status_text += f"\n\n示例采样器: {', '.join(sample_samplers)}"
                    if len(samplers) > 5:
                        status_text += f" (还有{len(samplers)-5}个...)"
                
                if len(schedulers) > 0:
                    sample_schedulers = schedulers[:5]
                    status_text += f"\n示例调度器: {', '.join(sample_schedulers)}"
                    if len(schedulers) > 5:
                        status_text += f" (还有{len(schedulers)-5}个...)"
                
                return status_text
            else:
                return self.localized.get('no_samplers_found')
                
        except Exception as e:
            return self.localized.get('get_samplers_error', str(e))

    def ui(self, is_img2img):
        # 获取采样器状态
        sampler_status = self.get_current_sampler_status()
        
        with gr.Row():
            sampler_status_text = gr.Textbox(
                label=self.localized.get('sampler_status'), 
                value=sampler_status, 
                interactive=False,
                lines=8  # 增加行数以显示更多信息
            )
            refresh_btn = gr.Button("🔄 刷新调度状态", size="sm")
        
        # 刷新按钮的回调函数
        def refresh_sampler_status():
            return self.get_current_sampler_status()
        
        refresh_btn.click(
            fn=refresh_sampler_status,
            outputs=sampler_status_text,
            show_progress=False
        )
        
        # 获取可用的采样器和调度器列表
        self.available_samplers = self.get_available_samplers()
        self.available_schedulers = self.get_available_schedulers()
        
        # 采样器选择区域
        with gr.Column():
            with gr.Row():
                gr.HTML(f"<h4>{self.localized.get('select_samplers_label')}</h4>")
                with gr.Row():
                    select_all_samplers_btn = gr.Button("✓ 全选", size="sm", variant="primary")
                    select_none_samplers_btn = gr.Button("✗ 全不选", size="sm", variant="secondary")
                    invert_samplers_btn = gr.Button("↕ 反选", size="sm", variant="secondary")
            
            sampler_checkboxes = []
            # 使用多列布局，每行3个复选框
            cols_per_row = 3
            rows = (len(self.available_samplers) + cols_per_row - 1) // cols_per_row
            for row in range(rows):
                with gr.Row():
                    for col in range(cols_per_row):
                        idx = row * cols_per_row + col
                        if idx < len(self.available_samplers):
                            sampler = self.available_samplers[idx]
                            checkbox = gr.Checkbox(
                                label=sampler,
                                value=True,  # 默认全选
                                scale=1
                            )
                            sampler_checkboxes.append(checkbox)
                        else:
                            # 填充空位以保持布局整齐
                            gr.HTML("")
        
        # 调度器选择区域
        with gr.Column():
            with gr.Row():
                gr.HTML(f"<h4>{self.localized.get('select_schedulers_label')}</h4>")
                with gr.Row():
                    select_all_schedulers_btn = gr.Button("✓ 全选", size="sm", variant="primary")
                    select_none_schedulers_btn = gr.Button("✗ 全不选", size="sm", variant="secondary")
                    invert_schedulers_btn = gr.Button("↕ 反选", size="sm", variant="secondary")
            
            scheduler_checkboxes = []
            # 使用多列布局，每行3个复选框
            scheduler_rows = (len(self.available_schedulers) + cols_per_row - 1) // cols_per_row
            for row in range(scheduler_rows):
                with gr.Row():
                    for col in range(cols_per_row):
                        idx = row * cols_per_row + col
                        if idx < len(self.available_schedulers):
                            scheduler = self.available_schedulers[idx]
                            checkbox = gr.Checkbox(
                                label=scheduler,
                                value=True,  # 默认全选
                                scale=1
                            )
                            scheduler_checkboxes.append(checkbox)
                        else:
                            # 填充空位以保持布局整齐
                            gr.HTML("")
        
        # 采样器按钮的回调函数
        def select_all_samplers():
            return [True] * len(self.available_samplers)
        
        def select_none_samplers():
            return [False] * len(self.available_samplers)
        
        def invert_samplers(*current_values):
            return [not value for value in current_values]
        
        # 调度器按钮的回调函数
        def select_all_schedulers():
            return [True] * len(self.available_schedulers)
        
        def select_none_schedulers():
            return [False] * len(self.available_schedulers)
        
        def invert_schedulers(*current_values):
            return [not value for value in current_values]
        
        # 绑定采样器按钮事件
        select_all_samplers_btn.click(
            fn=select_all_samplers,
            outputs=sampler_checkboxes,
            show_progress=False
        )
        
        select_none_samplers_btn.click(
            fn=select_none_samplers,
            outputs=sampler_checkboxes,
            show_progress=False
        )
        
        invert_samplers_btn.click(
            fn=invert_samplers,
            inputs=sampler_checkboxes,
            outputs=sampler_checkboxes,
            show_progress=False
        )
        
        # 绑定调度器按钮事件
        select_all_schedulers_btn.click(
            fn=select_all_schedulers,
            outputs=scheduler_checkboxes,
            show_progress=False
        )
        
        select_none_schedulers_btn.click(
            fn=select_none_schedulers,
            outputs=scheduler_checkboxes,
            show_progress=False
        )
        
        invert_schedulers_btn.click(
            fn=invert_schedulers,
            inputs=scheduler_checkboxes,
            outputs=scheduler_checkboxes,
            show_progress=False
        )
        
        with gr.Row():
            restore_original = gr.Checkbox(label=self.localized.get('restore_original_label'), value=True)
        
        with gr.Row():
            enable_composite = gr.Checkbox(
                label=self.localized.get('enable_composite_label'),
                value=False,
                info=self.localized.get('enable_composite_info')
            )
            composite_frequency = gr.Slider(
                minimum=1,
                maximum=20,
                step=1,
                value=6,
                label=self.localized.get('composite_frequency_label'),
                info=self.localized.get('composite_frequency_info')
            )
        
        with gr.Row():
            pause_duration = gr.Slider(
                minimum=0,
                maximum=3600,  # 最多1小时 = 3600秒
                step=1,
                value=0,
                label=self.localized.get('pause_duration_label'),
                info=self.localized.get('pause_duration_info')
            )
        
        # 控制按钮
        with gr.Row():
            force_stop_btn = gr.Button(
                self.localized.get('force_stop_label'),
                variant="stop",
                size="sm",
                info=self.localized.get('force_stop_info')
            )
            force_skip_btn = gr.Button(
                self.localized.get('force_skip_label'),
                variant="secondary",
                size="sm",
                info=self.localized.get('force_skip_info')
            )
        
        # 控制按钮的回调函数
        def force_stop():
            self.force_stop = True
            print(self.localized.get('force_stopped'))
            return "已发送强制中止信号"
        
        def force_skip():
            self.force_skip = True
            print(self.localized.get('force_skipped'))
            return "已发送强制跳过信号"
        
        force_stop_btn.click(
            fn=force_stop,
            outputs=None,
            show_progress=False
        )
        
        force_skip_btn.click(
            fn=force_skip,
            outputs=None,
            show_progress=False
        )
        
        # 返回所有需要的参数，包括采样器和调度器的选择状态
        return [restore_original, pause_duration, enable_composite, composite_frequency] + sampler_checkboxes + scheduler_checkboxes

    def run(self, p, restore_original, pause_duration, enable_composite, composite_frequency, *selection_args):
        # 重置控制变量
        self.force_stop = False
        self.force_skip = False
        
        # 解析选择的采样器和调度器
        num_samplers = len(self.available_samplers)
        num_schedulers = len(self.available_schedulers)
        
        # 前 num_samplers 个参数是采样器选择状态
        sampler_selections = selection_args[:num_samplers]
        # 后 num_schedulers 个参数是调度器选择状态
        scheduler_selections = selection_args[num_samplers:num_samplers + num_schedulers]
        
        # 获取选中的采样器和调度器
        selected_samplers = [sampler for sampler, selected in zip(self.available_samplers, sampler_selections) if selected]
        selected_schedulers = [scheduler for scheduler, selected in zip(self.available_schedulers, scheduler_selections) if selected]
        
        # 验证至少选择了一个采样器和调度器
        if not selected_samplers:
            raise Exception(self.localized.get('no_samplers_selected'))
        if not selected_schedulers:
            raise Exception(self.localized.get('no_schedulers_selected'))
        
        print(f"[自动遍历采样器脚本] 选中的采样器: {selected_samplers}")
        print(f"[自动遍历采样器脚本] 选中的调度器: {selected_schedulers}")
        
        # 保存原始设置
        original_sampler = p.sampler_name if hasattr(p, 'sampler_name') else getattr(opts, 'sampler_name', 'Euler')
        original_scheduler = p.scheduler if hasattr(p, 'scheduler') else getattr(opts, 'scheduler', 'Automatic')
        
        print(f"[自动遍历采样器脚本] 原始采样器: {original_sampler}, 原始调度器: {original_scheduler}")
        
        # 检查和设置输出目录
        print(f"[调试] 原始处理参数 outdir_samples: {getattr(p, 'outdir_samples', 'None')}")
        print(f"[调试] opts.outdir_samples: {getattr(opts, 'outdir_samples', 'None')}")
        print(f"[调试] opts.outdir_txt2img_samples: {getattr(opts, 'outdir_txt2img_samples', 'None')}")
        
        # 确保有一个有效的输出目录
        if not hasattr(p, 'outdir_samples') or p.outdir_samples is None:
            if hasattr(opts, 'outdir_txt2img_samples') and opts.outdir_txt2img_samples:
                p.outdir_samples = opts.outdir_txt2img_samples
                print(f"[调试] 使用 txt2img 输出目录: {p.outdir_samples}")
            elif hasattr(opts, 'outdir_samples') and opts.outdir_samples:
                p.outdir_samples = opts.outdir_samples
                print(f"[调试] 使用通用输出目录: {p.outdir_samples}")
            else:
                # 设置默认输出目录
                p.outdir_samples = './outputs/txt2img-images'
                print(f"[调试] 使用默认输出目录: {p.outdir_samples}")
        
        print(f"[调试] 最终使用的输出目录: {p.outdir_samples}")
        
        try:
            # 创建所有可能的组合（只使用选中的采样器和调度器）
            combinations = []
            for sampler in selected_samplers:
                for scheduler in selected_schedulers:
                    combinations.append((sampler, scheduler))
            
            print(f"[自动遍历采样器脚本] 开始生成，共{len(combinations)}个采样器组合")
            print(f"[自动遍历采样器脚本] 选中采样器数量: {len(selected_samplers)}, 选中调度器数量: {len(selected_schedulers)}")
            print(self.localized.get('selected_combinations', len(selected_samplers), len(selected_schedulers), len(combinations)))
            
            # 正确设置状态和进度
            total_steps = len(combinations)
            state.job_count = total_steps
            state.job_no = 0
            state.processing_has_refined_job_count = False
            state.begin()  # 开始处理状态
            
            try:
                all_images = []
                all_seeds = []
                all_subseeds = []
                all_infos = []
                
                # 用于合成图片的临时存储
                composite_images = []
                composite_counter = 0
                all_composite_images = []
                
                for i, (sampler_name, scheduler_name) in enumerate(combinations):
                    # 检查控制信号
                    if self.force_stop or state.interrupted:
                        print("[自动遍历采样器脚本] 检测到中止信号，停止处理")
                        if self.force_stop:
                            raise Exception(self.localized.get('force_stopped'))
                        else:
                            break
                    
                    if self.force_skip:
                        print(f"[自动遍历采样器脚本] 跳过组合: {sampler_name} + {scheduler_name}")
                        self.force_skip = False
                        continue
                    
                    # 更新进度信息
                    state.job_no = i
                    state.textinfo = self.localized.get('processing_combination', i+1, total_steps, sampler_name, scheduler_name)
                    print(self.localized.get('processing_combination', i+1, total_steps, sampler_name, scheduler_name))
                    
                    try:
                        # 保存原始采样器和调度器设置（在当前迭代中）
                        temp_original_sampler = p.sampler_name if hasattr(p, 'sampler_name') else None
                        temp_original_scheduler = p.scheduler if hasattr(p, 'scheduler') else None
                        
                        # 直接修改原始 p 对象的采样器和调度器
                        p.sampler_name = sampler_name
                        p.scheduler = scheduler_name
                        
                        # 确保输出目录设置正确
                        if not hasattr(p, 'outdir_samples') or p.outdir_samples is None:
                            if hasattr(opts, 'outdir_txt2img_samples') and opts.outdir_txt2img_samples:
                                p.outdir_samples = opts.outdir_txt2img_samples
                            elif hasattr(opts, 'outdir_samples') and opts.outdir_samples:
                                p.outdir_samples = opts.outdir_samples
                            else:
                                p.outdir_samples = './outputs/txt2img-images'
                        
                        if not hasattr(p, 'outdir_grids') or p.outdir_grids is None:
                            if hasattr(opts, 'outdir_txt2img_grids') and opts.outdir_txt2img_grids:
                                p.outdir_grids = opts.outdir_txt2img_grids
                            elif hasattr(opts, 'outdir_grids') and opts.outdir_grids:
                                p.outdir_grids = opts.outdir_grids
                            else:
                                p.outdir_grids = './outputs/txt2img-grids'
                        
                        print(f"[调试] 使用原始 p 对象，采样器: {p.sampler_name}, 调度器: {p.scheduler}")
                        print(f"[调试] 输出目录: {getattr(p, 'outdir_samples', 'None')}")
                        print(self.localized.get('sampler_loaded', sampler_name, scheduler_name))
                        
                        # 再次检查控制信号
                        if self.force_stop or state.interrupted:
                            if self.force_stop:
                                raise Exception(self.localized.get('force_stopped'))
                            else:
                                break
                        
                        # 更新生成状态文本
                        state.textinfo = self.localized.get('generating_text', sampler_name, scheduler_name, i+1, total_steps)
                        
                        # 生成图片
                        print(f"[调试] 开始生成图片，采样器: {sampler_name}, 调度器: {scheduler_name}")
                        try:
                            processed = process_images(p)
                            print(f"[调试] 图片生成成功，获得 {len(processed.images)} 张图片")
                        except Exception as process_error:
                            print(f"[调试] process_images 出错: {str(process_error)}")
                            raise process_error
                        
                        # 恢复原始采样器和调度器设置（为下一次迭代准备）
                        if temp_original_sampler is not None:
                            p.sampler_name = temp_original_sampler
                        if temp_original_scheduler is not None:
                            p.scheduler = temp_original_scheduler
                        
                        # 收集结果
                        all_images.extend(processed.images)
                        all_seeds.extend(processed.all_seeds)
                        all_subseeds.extend(processed.all_subseeds)
                        
                        # 在信息中添加采样器和调度器信息
                        info_with_sampler = f"Sampler: {sampler_name}, Scheduler: {scheduler_name}\n{processed.info}"
                        all_infos.append(info_with_sampler)
                        
                        # 立即更新WebUI预览
                        self.update_preview(all_images, all_seeds, all_subseeds, all_infos, p)
                        
                        # 如果启用了合成功能，保存第一张图片用于合成
                        if enable_composite and processed.images:
                            pil_img = processed.images[0]
                            if hasattr(pil_img, 'convert'):
                                composite_images.append((pil_img, f"{sampler_name}+{scheduler_name}"))
                                all_composite_images.append((pil_img, f"{sampler_name}+{scheduler_name}"))
                            else:
                                print(f"[调试] 图片对象类型异常: {type(pil_img)}")
                        
                        # 检查是否需要创建中间合成图片
                        if enable_composite and len(composite_images) >= composite_frequency:
                            print(self.localized.get('creating_composite', len(composite_images)))
                            state.textinfo = self.localized.get('composite_status', len(composite_images))
                            
                            composite_img = self.create_composite_image(composite_images)
                            if composite_img:
                                composite_counter += 1
                                
                                # 生成合成图片的信息
                                combination_names = [name for _, name in composite_images]
                                composite_info = self.localized.get('composite_info_text', ', '.join(combination_names))
                                
                                # 保存合成图片 - 确保输出目录存在
                                composite_filename = f"{self.localized.get('composite_image_prefix', len(composite_images))}{composite_counter}"
                                output_dir = getattr(p, 'outdir_samples', None) or getattr(opts, 'outdir_samples', './outputs/txt2img-images')
                                save_image(composite_img, output_dir, composite_filename, p.seed, p.prompt, opts.samples_format, info=composite_info, p=p)
                                
                                all_images.append(composite_img)
                                all_seeds.append(p.seed)
                                all_subseeds.append(p.subseed)
                                all_infos.append(composite_info)
                                
                                print(self.localized.get('composite_created', composite_filename))
                                
                                # 清空临时存储
                                composite_images = []
                        
                        # 暂停功能
                        if pause_duration > 0:
                            print(self.localized.get('pausing', pause_duration))
                            for remaining in range(int(pause_duration), 0, -1):
                                if self.force_stop or state.interrupted:
                                    print("[自动遍历采样器脚本] 暂停期间检测到中止信号")
                                    break
                                state.textinfo = self.localized.get('pause_status', sampler_name, scheduler_name, remaining, i+1, total_steps)
                                time.sleep(1)
                            
                            if not (self.force_stop or state.interrupted):
                                state.textinfo = self.localized.get('pause_ended')
                                print(self.localized.get('pause_ended'))
                        
                    except Exception as e:
                        error_msg = str(e)
                        if "force_stopped" in error_msg or "用户中断" in error_msg:
                            raise e
                        else:
                            print(self.localized.get('sampler_error', sampler_name, scheduler_name, error_msg))
                            continue
                
                # 处理剩余的合成图片
                if enable_composite and composite_images:
                    print(self.localized.get('creating_final_composite', len(composite_images)))
                    state.textinfo = self.localized.get('creating_final_status')
                    
                    final_composite_img = self.create_composite_image(composite_images)
                    if final_composite_img:
                        combination_names = [name for _, name in composite_images]
                        final_composite_info = self.localized.get('final_composite_info_text', ', '.join(combination_names))
                        
                        final_composite_filename = f"{self.localized.get('final_composite_prefix', len(composite_images))}"
                        output_dir = getattr(p, 'outdir_samples', None) or getattr(opts, 'outdir_samples', './outputs/txt2img-images')
                        save_image(final_composite_img, output_dir, final_composite_filename, p.seed, p.prompt, opts.samples_format, info=final_composite_info, p=p)
                        
                        all_images.append(final_composite_img)
                        all_seeds.append(p.seed)
                        all_subseeds.append(p.subseed)
                        all_infos.append(final_composite_info)
                        
                        print(self.localized.get('final_composite_created', final_composite_filename))
                
                # 创建包含所有组合的完整合成图片
                if enable_composite and all_composite_images:
                    print(self.localized.get('creating_complete_composite', len(all_composite_images)))
                    state.textinfo = self.localized.get('creating_complete_status')
                    
                    complete_composite_img = self.create_composite_image(all_composite_images, max_cols=6)
                    if complete_composite_img:
                        all_combination_names = [name for _, name in all_composite_images]
                        complete_composite_info = self.localized.get('complete_composite_info_text', len(all_composite_images), ', '.join(all_combination_names))
                        
                        complete_composite_filename = f"{self.localized.get('complete_composite_prefix', len(all_composite_images))}"
                        output_dir = getattr(p, 'outdir_samples', None) or getattr(opts, 'outdir_samples', './outputs/txt2img-images')
                        save_image(complete_composite_img, output_dir, complete_composite_filename, p.seed, p.prompt, opts.samples_format, info=complete_composite_info, p=p)
                        
                        all_images.append(complete_composite_img)
                        all_seeds.append(p.seed)
                        all_subseeds.append(p.subseed)
                        all_infos.append(complete_composite_info)
                        
                        print(self.localized.get('complete_composite_created', complete_composite_filename))
                
                print(self.localized.get('processing_complete', len(all_images)))
                
            except Exception as e:
                error_msg = str(e)
                print(f"[自动遍历采样器脚本] 处理过程中出错: {error_msg}")
                if not ("force_stopped" in error_msg or "用户中断" in error_msg):
                    # 如果不是用户主动中止，则继续返回已生成的结果
                    pass
            finally:
                state.end()  # 结束处理状态
            
            # 计算基础种子
            base_seed = all_seeds[0] if all_seeds else p.seed
            base_subseed = all_subseeds[0] if all_subseeds else p.subseed
            
            return Processed(
                p, 
                all_images, 
                base_seed, 
                "", 
                all_seeds=all_seeds,
                all_subseeds=all_subseeds,
                infotexts=[info for info in all_infos]
            )
            
        finally:
            # 重置控制变量
            self.force_stop = False
            self.force_skip = False
            
            # 恢复原始设置
            if restore_original:
                try:
                    if hasattr(p, 'sampler_name'):
                        p.sampler_name = original_sampler
                    if hasattr(p, 'scheduler'):
                        p.scheduler = original_scheduler
                    
                    # 也更新全局设置
                    if hasattr(opts, 'sampler_name'):
                        opts.sampler_name = original_sampler
                    if hasattr(opts, 'scheduler'):
                        opts.scheduler = original_scheduler
                    
                    print(self.localized.get('original_sampler_restored', original_sampler, original_scheduler))
                except Exception as e:
                    print(f"[自动遍历采样器脚本] 恢复原始设置时出错: {str(e)}")

    def create_composite_image(self, images_with_names, max_cols=4):
        """
        创建合成图片，将多个图片排列并在下方添加采样器组合名称
        
        Args:
            images_with_names: [(PIL.Image, combination_name), ...] 图片和组合名称的元组列表
            max_cols: 最大列数
        
        Returns:
            PIL.Image: 合成后的图片
        """
        if not images_with_names:
            return None
        
        # 获取第一张图片的尺寸作为基准
        base_width, base_height = images_with_names[0][0].size
        
        # 计算网格布局
        total_images = len(images_with_names)
        cols = min(total_images, max_cols)
        rows = (total_images + cols - 1) // cols  # 向上取整
        
        # 计算文字区域高度（用于显示组合名称）
        text_height = 60  # 增加高度以容纳更长的组合名称
        
        # 创建合成图片
        composite_width = cols * base_width
        composite_height = rows * (base_height + text_height)
        composite = Image.new('RGB', (composite_width, composite_height), 'white')
        
        # 尝试加载字体
        try:
            # 尝试使用系统字体
            font = ImageFont.truetype("arial.ttf", 16)  # 稍微减小字体以适应更长的名称
        except:
            try:
                font = ImageFont.truetype("simsun.ttc", 16)  # 中文字体
            except:
                font = ImageFont.load_default()
        
        draw = ImageDraw.Draw(composite)
        
        # 放置图片和文字
        for i, (img, combination_name) in enumerate(images_with_names):
            row = i // cols
            col = i % cols
            
            # 计算位置
            x = col * base_width
            y = row * (base_height + text_height)
            
            # 调整图片尺寸（如果需要）
            if img.size != (base_width, base_height):
                img = img.resize((base_width, base_height), Image.Resampling.LANCZOS)
            
            # 粘贴图片
            composite.paste(img, (x, y))
            
            # 添加组合名称文字
            text_y = y + base_height + 5
            
            # 计算文字居中位置
            try:
                bbox = draw.textbbox((0, 0), combination_name, font=font)
                text_width = bbox[2] - bbox[0]
            except:
                text_width = len(combination_name) * 8  # 估算宽度
            
            text_x = x + (base_width - text_width) // 2
            
            # 绘制文字（添加白色背景以提高可读性）
            draw.rectangle([text_x-2, text_y-2, text_x+text_width+2, text_y+20], fill='white', outline='black')
            draw.text((text_x, text_y), combination_name, fill='black', font=font)
        
        return composite

    def update_preview(self, all_images, all_seeds, all_subseeds, all_infos, p):
        """
        更新WebUI预览窗口，显示当前所有生成的图片
        
        Args:
            all_images: 所有已生成的图片列表
            all_seeds: 所有种子列表
            all_subseeds: 所有子种子列表
            all_infos: 所有信息列表
            p: 处理参数对象
        """
        try:
            if all_images:
                # 更新状态以显示最新的图片
                processed_preview = Processed(p, all_images, all_seeds[0] if all_seeds else p.seed, "")
                processed_preview.images = all_images
                # 这里可以添加更多的预览更新逻辑，如果WebUI支持的话
        except Exception as e:
            print(f"[自动遍历采样器脚本] 更新预览时出错: {str(e)}")
        
        return None
