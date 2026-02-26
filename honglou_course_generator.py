import streamlit as st
import time

# Set page config
st.set_page_config(page_title="红楼梦课程生成器", layout="wide")

# Title and description
st.title("📚 红楼梦课程自动化生成工作流")
st.markdown("这是一个基于 Streamlit 的自动化工作流演示。它可以帮助你快速生成课程文稿。")

# Sidebar for inputs
with st.sidebar:
    st.header("课程设置")
    theme = st.text_input("课程主题", value="红楼梦中的饮食文化")
    grade = st.selectbox("适用年级", ["三年级", "四年级", "五年级", "六年级"], index=2)
    
    st.divider()
    
    st.subheader("参考规则")
    use_wenben = st.checkbox("使用文本研读规则 (wenben.md)", value=True)
    use_sheji = st.checkbox("使用设计前提规则 (shejiqianti.md)", value=True)

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("当前配置")
    st.info(f"**主题**：{theme}")
    st.info(f"**年级**：{grade}")
    
    if st.button("开始生成文稿", type="primary"):
        with st.status("正在生成中...", expanded=True) as status:
            st.write("🔍 正在读取规则文件...")
            time.sleep(1)
            
            st.write("🧠 正在分析学情...")
            time.sleep(1)
            
            st.write("📝 正在撰写大纲...")
            time.sleep(1)
            
            st.write("✨ 正在生成正文...")
            time.sleep(1)
            
            status.update(label="生成完成！", state="complete", expanded=False)
        
        st.success("文稿已生成！")
        
        # Simulated output
        output_text = f"""
# 《{theme}》课程文稿
## 适用年级：{grade}

### 一、 课程目标
1. 让学生了解《红楼梦》中关于{theme}的描写。
2. 结合{grade}学生的认知特点，培养对传统文化的兴趣。

### 二、 教学过程
（此处为自动化生成的详细内容...）

基于《红楼梦》文本，我们可以看到...
        """
        st.session_state['output'] = output_text

with col2:
    st.subheader("生成结果")
    if 'output' in st.session_state:
        st.text_area("文稿预览", value=st.session_state['output'], height=400)
        st.download_button("下载文稿", data=st.session_state['output'], file_name=f"{theme}_教案.md")
    else:
        st.info("请点击左侧“开始生成文稿”按钮")
