import streamlit as st
import time
import os
from openai import OpenAI
import io
import json
import re

# Page config
st.set_page_config(page_title="AI 课程设计工作台 2.0", layout="wide", page_icon="📚")

# --- Helper Functions ---

def get_llm_client():
    """Initialize OpenAI client using Streamlit secrets"""
    try:
        api_key = st.secrets["api"]["key"]
        base_url = st.secrets["api"]["base_url"]
        return OpenAI(api_key=api_key, base_url=base_url)
    except Exception as e:
        st.error(f"API 配置错误: {e}. 请检查 .streamlit/secrets.toml")
        return None

def call_llm(messages, model=None, stream=False, temperature=0.7, json_mode=False):
    """Wrapper for LLM API calls with optional streaming"""
    client = get_llm_client()
    if not client:
        return "API Client Error"
    
    if model is None:
        model = st.secrets["api"].get("model", "deepseek-chat")

    try:
        # DeepSeek doesn't strictly enforce response_format={"type": "json_object"} like OpenAI
        # but we can instruct it in the prompt. 
        # For simplicity in this wrapper, we rely on prompt engineering for JSON.
        
        if stream:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                stream=True,
                max_tokens=4000
            )
            return response
        else:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                stream=False,
                max_tokens=4000
            )
            return response.choices[0].message.content
    except Exception as e:
        return f"LLM Call Error: {str(e)}"

# --- Step Functions (Refactored) ---

def step1_analyze_premise(book_name, grade, active_rules, uploaded_rules):
    """Step 1: Analyze Premise & Student Needs (Supports Uploaded Rules)"""
    
    rules_context = ""
    
    # Process built-in rules
    for rule_name, rule_path in active_rules.items():
        try:
            if os.path.exists(rule_path):
                with open(rule_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    rules_context += f"\n\n--- 规则: {rule_name} ---\n{content}"
        except Exception as e:
            st.warning(f"读取内置规则 {rule_name} 失败: {e}")

    # Process uploaded rules
    if uploaded_rules:
        for uploaded_file in uploaded_rules:
            try:
                stringio = io.StringIO(uploaded_file.getvalue().decode("utf-8"))
                content = stringio.read()
                rules_context += f"\n\n--- 用户自定义规则: {uploaded_file.name} ---\n{content}"
            except Exception as e:
                st.warning(f"读取自定义规则 {uploaded_file.name} 失败: {e}")

    prompt = f"""
    你是一位资深的 K-12 中文课程设计师。
    任务：为《{book_name}》设计针对 {grade} 学生的课程前提分析报告。
    
    请严格基于以下规则库进行分析（如有冲突，以用户自定义规则为准）：
    {rules_context}
    
    请输出一份【课程设计前提分析报告】，包含以下内容：
    1. **学情深度分析**：结合认知规则，分析该年级学生阅读本书的具体障碍。
    2. **核心素养目标**：确立文化、语言、思维、审美四维目标。
    3. **文本研读策略**：针对本书特点的特定解读视角。
    
    输出格式要求：清晰的 Markdown 格式。
    """
    
    return call_llm([{"role": "user", "content": prompt}], stream=True)

def clean_json_string(json_str):
    """
    Attempt to extract a valid JSON object/array from a string that might contain
    markdown code blocks or other text.
    """
    # Remove markdown code blocks
    json_str = json_str.replace("```json", "").replace("```", "").strip()
    
    # Try to find the first '{' and the last '}'
    match = re.search(r'\{.*\}', json_str, re.DOTALL)
    if match:
        return match.group(0)
    
    return json_str

def step2_generate_outlines_json(premise_report, book_name, grade):
    """Step 2: Generate Outlines in JSON format for checkbox selection"""
    prompt = f"""
    基于以下分析报告：
    {premise_report}
    
    请为《{book_name}》（{grade}）设计 3 个不同的课程主题大纲方案。
    每个方案包含 5 节课。
    
    **关键要求**：
    1. 请务必只输出标准的 JSON 格式。
    2. 不要包含任何 markdown 代码块标记（如 ```json），不要有任何开场白或结束语。
    3. 直接以 {{ 开头，以 }} 结尾。
    
    JSON 结构示例：
    {{
        "schemes": [
            {{
                "theme_title": "方案一：大观园的舌尖美味",
                "rationale": "切入点说明...",
                "lessons": [
                    {{"title": "第1课：...", "objective": "..."}},
                    {{"title": "第2课：...", "objective": "..."}},
                    ...
                ]
            }},
            ...
        ]
    }}
    """
    return call_llm([{"role": "user", "content": prompt}], stream=False) # Use non-stream for reliable JSON parsing

def step3_generate_lesson_content(lesson_title, lesson_objective, book_name, grade):
    """Step 3: Generate Content for a specific lesson"""
    prompt = f"""
    你正在设计《{book_name}》（{grade}）的详细教案。
    当前课程：{lesson_title}
    教学目标：{lesson_objective}
    
    请编写详细教案，严格遵循以下【授课流程结构】：
    1. **导学视频 (3分钟)**：激趣引入 + 背景知识铺垫 + 任务发布。请写出视频脚本/逐字稿。
    2. **课堂阅读与练习 (15分钟)**：
       - 阅读材料：指定阅读章节或选段。
       - 练习题：设计 2-3 道具体的练习题（如连线、填空、简答），用于检测阅读效果。
    3. **总结视频 (3分钟)**：核对答案 + 延伸思考 + 情感升华。请写出视频脚本/逐字稿。
    4. **课后任务**：布置一个有趣的家庭作业。
    
    语言风格：生动幽默，贴近小学生生活，使用“支架式教学”。
    """
    return call_llm([{"role": "user", "content": prompt}], stream=True)

# --- UI Layout ---

st.title("📚 AI 课程设计工作台 2.0")
st.caption("个性化规则 · 动态交互 · 积木式组装")

# Sidebar: Rule Management System
with st.sidebar:
    st.header("🛠️ 规则配置中心")
    
    with st.expander("1. 基础信息", expanded=True):
        book_name = st.text_input("书籍名称", value="红楼梦")
        grade = st.selectbox("适用年级", ["三年级", "四年级", "五年级", "六年级"], index=2)

    with st.expander("2. 内置规则库", expanded=True):
        st.caption("勾选要启用的通用规则：")
        use_wenben = st.checkbox("文本研读规则 (通用)", value=True)
        use_sheji = st.checkbox("设计前提规则 (通用)", value=True)
        use_xuesheng = st.checkbox("学生认知规则 (通用)", value=True)
        
        active_rules = {}
        if use_wenben: active_rules["文本研读"] = os.path.join("rules", "wenben.md")
        if use_sheji: active_rules["设计前提"] = os.path.join("rules", "shejiqianti.md")
        if use_xuesheng: active_rules["学生认知"] = os.path.join("rules", "xeusheng.md")

    with st.expander("3. 个性化规则上传", expanded=True):
        st.caption("上传针对特定学校/学生的规则文件 (.md, .txt)")
        uploaded_rules = st.file_uploader("拖拽文件到这里", type=['md', 'txt'], accept_multiple_files=True)
        if uploaded_rules:
            st.success(f"已加载 {len(uploaded_rules)} 个自定义规则")

# Session State Initialization
if "premise_report" not in st.session_state: st.session_state.premise_report = ""
if "chat_history_step1" not in st.session_state: st.session_state.chat_history_step1 = []
if "outline_data" not in st.session_state: st.session_state.outline_data = None
if "selected_lessons" not in st.session_state: st.session_state.selected_lessons = []
if "chat_history_step2" not in st.session_state: st.session_state.chat_history_step2 = []
if "generated_lessons" not in st.session_state: st.session_state.generated_lessons = {} # Store content per lesson
if "current_lesson_edit" not in st.session_state: st.session_state.current_lesson_edit = None
if "chat_history_step3" not in st.session_state: st.session_state.chat_history_step3 = []

# Tabs
tab1, tab2, tab3 = st.tabs(["📊 1. 学情分析", "📝 2. 大纲策划", "✍️ 3. 内容填充"])

# --- Tab 1: Analysis ---
with tab1:
    st.header("Step 1: 课程设计前提分析")
    
    col_report, col_chat = st.columns([3, 2])
    
    with col_report:
        if st.button("🚀 生成分析报告", type="primary", use_container_width=True):
            report_placeholder = st.empty()
            full_response = ""
            
            with st.spinner("正在融合规则库进行深度分析..."):
                stream = step1_analyze_premise(book_name, grade, active_rules, uploaded_rules)
                
                if isinstance(stream, str):
                    st.error(stream)
                else:
                    for chunk in stream:
                        if chunk.choices[0].delta.content:
                            full_response += chunk.choices[0].delta.content
                            report_placeholder.markdown(full_response + "▌")
                    
                    report_placeholder.markdown(full_response)
                    st.session_state.premise_report = full_response
                    st.toast("分析报告生成完毕！", icon="✅")
        
        if st.session_state.premise_report:
            st.markdown("### 分析报告预览")
            st.markdown(st.session_state.premise_report)

    with col_chat:
        st.subheader("💬 调整与反馈")
        for msg in st.session_state.chat_history_step1:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
        
        col_btn1, col_btn2 = st.columns(2)
        if col_btn1.button("更关注学困生", key="btn_s1_1"):
            user_input = "请修改报告，特别增加针对阅读基础薄弱学生的关注点。"
        if col_btn2.button("增加互动策略", key="btn_s1_2"):
            user_input = "请在阅读策略部分，增加更多课堂互动环节的设计。"
            
        if prompt := st.chat_input("对报告不满意？直接告诉我...", key="chat_step1"):
            user_input = prompt

        if 'user_input' in locals():
            st.session_state.chat_history_step1.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.write(user_input)
            
            with st.chat_message("assistant"):
                with st.spinner("正在根据您的意见修改报告..."):
                    mod_messages = [
                        {"role": "system", "content": "你是一个专业的课程编辑。请根据用户的指令修改当前的分析报告。直接输出修改后的完整报告 Markdown。"},
                        {"role": "user", "content": f"当前报告内容：\n{st.session_state.premise_report}\n\n修改指令：{user_input}"}
                    ]
                    chat_placeholder = st.empty()
                    full_chat_response = ""
                    stream = call_llm(mod_messages, stream=True)
                    for chunk in stream:
                        if chunk.choices[0].delta.content:
                            full_chat_response += chunk.choices[0].delta.content
                            chat_placeholder.markdown(full_chat_response + "▌")
                    chat_placeholder.markdown(full_chat_response)
                    st.session_state.premise_report = full_chat_response
                    st.session_state.chat_history_step1.append({"role": "assistant", "content": full_chat_response})
                    st.rerun()

# --- Tab 2: Outlines (Refactored for Checkbox Selection) ---
with tab2:
    st.header("Step 2: 课程大纲策划与组装")
    
    if not st.session_state.premise_report:
        st.warning("请先在 Tab 1 完成学情分析。")
    else:
        col_outline, col_chat_outline = st.columns([3, 2])
        
        with col_outline:
            if st.button("🧠 生成大纲方案 (JSON)", type="primary", use_container_width=True):
                with st.spinner("正在构思课程架构..."):
                    json_str = step2_generate_outlines_json(st.session_state.premise_report, book_name, grade)
                    
                    # Clean up the JSON string
                    json_str_clean = clean_json_string(json_str)
                    
                    try:
                        st.session_state.outline_data = json.loads(json_str_clean)
                        st.toast("方案已生成，请勾选你喜欢的课程！", icon="✅")
                    except json.JSONDecodeError as e:
                        st.error(f"生成的格式有误: {e}")
                        with st.expander("查看原始输出"):
                            st.text(json_str)
                        with st.expander("查看清洗后的输出"):
                            st.text(json_str_clean)

            if st.session_state.outline_data:
                st.subheader("� 积木式组装")
                st.info("请从下列方案中勾选你心仪的单节课，它们将自动组装成您的最终课程库。")
                
                # Checkbox UI
                selected = []
                for scheme_idx, scheme in enumerate(st.session_state.outline_data.get("schemes", [])):
                    with st.expander(f"📌 {scheme['theme_title']}", expanded=True):
                        st.write(f"*{scheme['rationale']}*")
                        for lesson_idx, lesson in enumerate(scheme['lessons']):
                            # Create a unique key for each checkbox
                            cb_key = f"scheme_{scheme_idx}_lesson_{lesson_idx}"
                            if st.checkbox(f"{lesson['title']}", key=cb_key, help=lesson.get('objective', '')):
                                selected.append(lesson)
                
                st.session_state.selected_lessons = selected
                
                if selected:
                    st.divider()
                    st.success(f"已选择 {len(selected)} 节课进入课程库")
                    with st.expander("查看已选课程清单"):
                        for l in selected:
                            st.write(f"- {l['title']}")

        with col_chat_outline:
            st.subheader("💬 大纲调整")
            for msg in st.session_state.chat_history_step2:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
            
            if prompt := st.chat_input("对大纲方案不满意？告诉我...", key="chat_step2"):
                # Logic to regenerate JSON based on feedback (Simplified for now)
                st.warning("大纲调整功能正在开发中（需要复杂的 JSON 结构化修改逻辑）。建议直接点击生成按钮重试，或在左侧勾选后去 Tab 3 修改具体内容。")

# --- Tab 3: Content (Refactored for Iteration) ---
with tab3:
    st.header("Step 3: 内容填充与多轮打磨")
    
    if not st.session_state.selected_lessons:
        st.warning("请先在 Tab 2 勾选至少一节课程。")
    else:
        # Lesson Selector
        lesson_titles = [l['title'] for l in st.session_state.selected_lessons]
        selected_lesson_title = st.selectbox("选择要编辑的课程", lesson_titles)
        
        # Find the full lesson object
        current_lesson = next((l for l in st.session_state.selected_lessons if l['title'] == selected_lesson_title), None)
        
        col_content, col_chat_content = st.columns([3, 2])
        
        with col_content:
            # Check if content already generated
            existing_content = st.session_state.generated_lessons.get(selected_lesson_title, "")
            
            if st.button("✍️ 生成/重写本课教案", type="primary", use_container_width=True):
                with st.spinner(f"正在撰写《{selected_lesson_title}》..."):
                    content_placeholder = st.empty()
                    full_response = ""
                    stream = step3_generate_lesson_content(current_lesson['title'], current_lesson.get('objective', ''), book_name, grade)
                    
                    if isinstance(stream, str):
                        st.error(stream)
                    else:
                        for chunk in stream:
                            if chunk.choices[0].delta.content:
                                full_response += chunk.choices[0].delta.content
                                content_placeholder.markdown(full_response + "▌")
                        content_placeholder.markdown(full_response)
                        st.session_state.generated_lessons[selected_lesson_title] = full_response
                        st.session_state.current_lesson_edit = full_response
            
            elif existing_content:
                st.markdown(existing_content)
                st.session_state.current_lesson_edit = existing_content

        with col_chat_content:
            st.subheader("💬 教案打磨")
            
            # Filter chat history for current lesson? Or keep global? 
            # Keeping global for simplicity, or we can structure it per lesson.
            for msg in st.session_state.chat_history_step3:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
            
            col_cbtn1, col_cbtn2 = st.columns(2)
            if col_cbtn1.button("语言更幽默", key="btn_s3_1"):
                user_input = "请把这节课的语言风格改得更幽默有趣一点，适合孩子。"
            if col_cbtn2.button("简化练习题", key="btn_s3_2"):
                user_input = "练习题有点难，请简化一下，最好换成选择题。"

            if prompt := st.chat_input("哪里需要修改？...", key="chat_step3"):
                user_input = prompt
            
            if 'user_input' in locals() and st.session_state.current_lesson_edit:
                st.session_state.chat_history_step3.append({"role": "user", "content": f"[{selected_lesson_title}] {user_input}"})
                with st.chat_message("user"):
                    st.write(f"[{selected_lesson_title}] {user_input}")
                
                with st.chat_message("assistant"):
                    with st.spinner("正在修改..."):
                        mod_messages = [
                            {"role": "system", "content": "你是一个专业的课程编辑。直接输出修改后的完整教案 Markdown。"},
                            {"role": "user", "content": f"当前教案：\n{st.session_state.current_lesson_edit}\n\n修改指令：{user_input}"}
                        ]
                        
                        chat_placeholder = st.empty()
                        full_chat_response = ""
                        stream = call_llm(mod_messages, stream=True)
                        for chunk in stream:
                            if chunk.choices[0].delta.content:
                                full_chat_response += chunk.choices[0].delta.content
                                chat_placeholder.markdown(full_chat_response + "▌")
                        
                        chat_placeholder.markdown(full_chat_response)
                        
                        # Update state
                        st.session_state.generated_lessons[selected_lesson_title] = full_chat_response
                        st.session_state.current_lesson_edit = full_chat_response
                        st.session_state.chat_history_step3.append({"role": "assistant", "content": "已修改完成。"})
                        st.rerun()
