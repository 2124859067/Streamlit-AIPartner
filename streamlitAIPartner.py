import os
from openai import OpenAI
from dotenv import load_dotenv  #用来加载.env文件
import sys
import streamlit as st
#确实想用 .env 管理配置，应该加上 load_dotenv()
load_dotenv()
#deepseek回应的消息中带有型返回内容里包含 emoji（😊），print 时 GBK 无法编码这个字符，所以报 UnicodeEncodeError
#导入这两个代码则可以读取GBK编码import sys sys.stdout.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

#设置页面配置项
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="👻",
    layout="wide",#布局
    initial_sidebar_state="expanded",#控制侧边栏状态
    menu_items={}
)

#大标题
st.title("AI智能伴侣💗")

#logo
#st.logo=()

#系统提示词
system_prompt="你是一个可爱活泼的AI助手，叫咪咪"

#初始化聊天信息
# Streamlit 每次交互都会把脚本从头到尾重跑一遍，但 st.session_state 里的东西不会清空
# 这句意思：只有第一次运行时（记忆本里还没有 messages1）才创建它
# 之后每次重跑都会跳过，从而保住之前攒下的全部对话
if "messages1" not in st.session_state:
    st.session_state.messages1=[ {"role": "system", "content": system_prompt}] #系统消息：设定模型"是谁、怎么回答"（优先级高，贯穿全程）

#展示聊天信息
for msg in st.session_state.messages1: #{"role": "system", "content": system_prompt}
    if msg["role"] == "system":
        continue   # 跳过系统消息，不把角色设定显示在聊天界面上
    st.chat_message(msg["role"]).write(msg["content"])

#创建客户端
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),#加入load_dotew()后则可以使用.env文件中的配置
    base_url="https://api.deepseek.com",
)



#消息输入框
user_input = st.chat_input("请输入你想问的问题")
if user_input:#字符串会自动转化为布尔值，如果字符串非空则为True 否则相反
    st.chat_message("user").write(user_input)#"role": "user", "content"
    #保存用户输入的消息
    st.session_state.messages1.append({"role": "user", "content": user_input})
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=st.session_state.messages1,
        #流式输出，逐字输出内容
        stream=True,
        extra_body={"thinking": {"type": "disabled"}}#关闭思考模式，回答更快
    )
    #模型的回复内容赋给ai_response变量
    #ai_response = response.choices[0].message.content #非流式输出的结果
    #st.chat_message("assistant").write(ai_response)
    #print(f"模型给出的回答：  {ai_response}")

    # #输出大模型返回的流式输出的结果
    # """"choices": [
    #     {
    #         "index": 0,
    #         "delta": {
    #             "content": "我可以",
    #             "reasoning_content": null
    #         },
    #         "logprobs": null,
    #         "finish_reason": null
    #     }
    # ]"""
    stream_messages=st.empty()#创建一个空的组件用于展示大模型的返回结果
    stream_data= ""
    for data in response:
        if data.choices[0].delta.content is not None:
            content=data.choices[0].delta.content
            stream_data+=content
            stream_messages.chat_message("assistant").write(stream_data)

    #保存大模型返回的信息
    st.session_state.messages1.append({"role": "assistant", "content": stream_data}) #将模型回复加入messages1列表中
    print(f"-------->{st.session_state.messages1}")