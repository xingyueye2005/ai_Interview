#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 模拟面试 Agent 路由模块

功能：
- 上传简历（PDF/DOC/DOCX/TXT）
- 根据简历生成首道面试题
- 一轮一问一答，AI 面试官根据回答决定继续提问或结束
- 面试结束后对整场面试打分并给出点评

使用通义千问（DashScope / ChatTongyi）LLM。
"""

import os
import re
import json
import uuid
import tempfile
import traceback
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel
from dotenv import load_dotenv

# 读取环境变量
load_dotenv()

# --------------------- LLM 初始化 ---------------------
# 使用用户提供的模型接入方式：ChatTongyi
try:
    from langchain_community.chat_models.tongyi import ChatTongyi
except Exception:  # noqa: BLE001
    try:
        from langchain_community.chat_models import ChatTongyi  # type: ignore
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "缺少 langchain 相关依赖，请先执行：pip install langchain langchain-community dashscope"
        ) from e


_llm = None


def get_llm():
    """获取（并懒加载）LLM 实例"""
    global _llm
    if _llm is None:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="未配置 DASHSCOPE_API_KEY，请在 .env 中配置")
        print("已读取密钥：", api_key[:8] + "****")
        _llm = ChatTongyi(
            model="deepseek-v4-flash",
            temperature=0.1,
            max_tokens=2048,
            streaming=False,
            verbose=True,
            dashscope_api_key=api_key,
        )
    return _llm


# --------------------- 简历解析工具 ---------------------
try:
    import pdfplumber  # 解析 PDF 文本
except Exception:  # noqa: BLE001
    pdfplumber = None  # type: ignore

try:
    from docx import Document as DocxDocument  # 解析 .docx
except Exception:  # noqa: BLE001
    DocxDocument = None  # type: ignore


def _parse_pdf(path: str) -> str:
    if pdfplumber is None:
        raise HTTPException(status_code=500, detail="缺少 pdfplumber 依赖，无法解析 PDF")
    text_parts: List[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    return "\n".join(text_parts).strip()


def _parse_docx(path: str) -> str:
    if DocxDocument is None:
        raise HTTPException(status_code=500, detail="缺少 python-docx 依赖，无法解析 DOCX")
    doc = DocxDocument(path)
    text_parts = [p.text for p in doc.paragraphs if p.text]
    # 简单支持表格中的文本
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    text_parts.append(cell.text)
    return "\n".join(text_parts).strip()


def _parse_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()


def extract_resume_text(file: UploadFile) -> str:
    """根据扩展名选择解析器，提取简历文本"""
    filename = (file.filename or "").lower()
    suffix = os.path.splitext(filename)[1]

    # 写到临时文件，便于第三方库读取
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file.file.read())
        tmp_path = tmp.name

    try:
        if suffix == ".pdf":
            return _parse_pdf(tmp_path)
        if suffix == ".docx":
            return _parse_docx(tmp_path)
        if suffix in (".txt", ".md"):
            return _parse_txt(tmp_path)
        if suffix == ".doc":
            # .doc 在纯 Python 中解析较复杂，退化为读取原始字节并尝试按文本解析
            try:
                return _parse_txt(tmp_path)
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=400, detail=".doc 格式暂不支持，请另存为 .docx 或 PDF") from e
        raise HTTPException(status_code=400, detail=f"不支持的文件类型：{suffix or '未知'}，支持 PDF/DOCX/TXT")
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


# --------------------- 内存状态存储 ---------------------
# 一次性面试：使用内存字典保存会话（重启会丢失）。
# 结构：
#   interview_id -> {
#       "resume_id": str,
#       "resume_text": str,
#       "history": [ {"role": "ai"|"user", "content": str} ],
#       "created_at": datetime,
#       "ended": bool,
#       "final_score": int|None,
#       "final_feedback": str|None,
#   }

_interview_store: Dict[str, dict] = {}
_resume_store: Dict[str, dict] = {}


# --------------------- 路由 ---------------------
router = APIRouter(prefix="/agent", tags=["agent相关"])

# 最少提问轮数：在未达到此轮数前，即使 LLM 返回 end=true 也会强制继续追问
MIN_INTERVIEW_ROUNDS = 4


class _InterviewAnswer(BaseModel):
    interviewId: str
    answer: str


class _InterviewIdBody(BaseModel):
    resumeId: Optional[str] = None
    interviewId: Optional[str] = None


# --------------------- 工具函数：调用 LLM ---------------------
def _ask_llm(prompt: str, system: Optional[str] = None) -> str:
    """统一封装：调用 LLM，并返回纯文本回答"""
    llm = get_llm()
    messages: List[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        # langchain ChatTongyi 接受 messages 列表（dict）
        response = llm.invoke(messages)
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        raise HTTPException(status_code=502, detail=f"调用大模型失败：{e}") from e

    # 兼容不同返回结构
    if hasattr(response, "content"):
        return str(response.content).strip()
    if isinstance(response, dict) and "content" in response:
        return str(response["content"]).strip()
    return str(response).strip()


def _extract_json(text: str) -> dict:
    """从大模型回答中抽取 JSON 块（兼容 ```json ... ``` 包裹或裸 JSON）"""
    candidate = text.strip()
    # 1) 优先处理 ```json ... ``` 或 ``` ... ```
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", candidate, re.IGNORECASE)
    if m:
        candidate = m.group(1).strip()
    else:
        # 2) 尝试找到最外层的 { ... }
        first = candidate.find("{")
        last = candidate.rfind("}")
        if first != -1 and last != -1 and last > first:
            candidate = candidate[first:last + 1]

    try:
        return json.loads(candidate)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=502, detail=f"大模型返回的 JSON 解析失败：{e}\n原始返回：{text[:300]}") from e


# --------------------- 接口 1：简历上传 ---------------------
@router.post("/resume/upload")
async def upload_resume(file: UploadFile = File(...)):
    """上传简历文件，提取文本并返回 resumeId"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="未提供文件名")

    try:
        text = extract_resume_text(file)
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"解析简历失败：{e}") from e

    if not text:
        raise HTTPException(status_code=400, detail="未能从简历中提取到任何文本")

    resume_id = "resume-" + uuid.uuid4().hex[:12]
    _resume_store[resume_id] = {
        "filename": file.filename,
        "resume_text": text,
        "created_at": datetime.utcnow().isoformat(),
    }

    # 截取简历开头一部分用于展示
    preview = text[:120].replace("\r", " ").replace("\n", " ")
    return {
        "resumeId": resume_id,
        "filename": file.filename,
        "preview": preview,
    }


# --------------------- 接口 2：开始面试 / 生成首道题 ---------------------
@router.post("/interview/start")
async def start_interview(body: _InterviewIdBody):
    """根据 resumeId 开启一场面试，并返回首道题"""
    resume_id = body.resumeId
    if not resume_id or resume_id not in _resume_store:
        raise HTTPException(status_code=400, detail="resumeId 无效，请先上传简历")

    resume_text = _resume_store[resume_id]["resume_text"]

    system_prompt = (
        "你是一名资深面试官，将基于候选人的简历进行多轮面试。"
        "只输出 JSON，不要任何额外文字。"
        "JSON 字段：question（字符串，首道面试题）。"
    )
    user_prompt = (
        "以下是候选人的简历内容，请根据简历中提到的具体项目、技术栈或工作经历，"
        "提出一道开放性的首道面试题（例如：请详细介绍你在某个项目中的角色、技术选型和遇到的困难）。\n\n"
        f"【简历】\n{resume_text[:3000]}\n\n"
        "只返回 JSON：{\"question\": \"...\"}"
    )

    answer = _ask_llm(user_prompt, system=system_prompt)
    try:
        data = _extract_json(answer)
    except HTTPException:
        data = {}
    question = str(data.get("question") or "").strip()
    if not question:
        # 兜底：若 LLM 返回内容不符合预期，至少给出一道通用但绑定简历的问题
        preview = resume_text[:80].replace("\r", " ").replace("\n", " ")
        question = f"请先简要介绍一下你自己：{preview}……的这段经历具体是怎样的？你在其中承担了什么角色？"

    interview_id = "interview-" + uuid.uuid4().hex[:12]
    _interview_store[interview_id] = {
        "resume_id": resume_id,
        "resume_text": resume_text,
        "history": [{"role": "ai", "content": question}],
        "rounds": 1,  # 面试官已问过的轮数（含首题）
        "created_at": datetime.utcnow().isoformat(),
        "ended": False,
        "final_score": None,
        "final_feedback": None,
    }

    return {
        "interviewId": interview_id,
        "firstQuestion": question,
    }


# --------------------- 接口 3：问答（一问一答） ---------------------
@router.post("/interview/answer")
async def send_answer(body: _InterviewAnswer):
    """提交回答，AI 面试官决定下一题或结束面试"""
    if not body.interviewId or body.interviewId not in _interview_store:
        raise HTTPException(status_code=400, detail="interviewId 无效")
    session = _interview_store[body.interviewId]
    if session["ended"]:
        raise HTTPException(status_code=400, detail="该面试已结束，请重新开始")

    answer_text = (body.answer or "").strip()
    if not answer_text:
        raise HTTPException(status_code=400, detail="回答内容不能为空")

    session["history"].append({"role": "user", "content": answer_text})

    resume_text = session["resume_text"]
    current_round = int(session.get("rounds", 1))

    # 组装对话上下文（保留最近若干轮）
    recent_history = session["history"][-14:]
    history_text = "\n".join(
        f"【{'面试官' if h['role'] == 'ai' else '候选人'}】{h['content']}"
        for h in recent_history
    )

    system_prompt = (
        "你是一名资深面试官，正在基于候选人的简历进行多轮面试。"
        "请严格按照候选人简历中的项目、技术栈、工作经历、角色职责、遇到的困难、成果数据等维度逐个追问，"
        "每道题都应具体、有针对性，避免泛泛而谈；问题可覆盖：项目细节、技术选型、复杂场景、跨团队协作、数据指标、错误复盘等。"
        "只输出 JSON，不要任何额外文字。"
        "JSON 字段：end（布尔值，是否结束面试）；"
        "question（字符串，下一道面试题，必须与简历中的具体经历相关，并与上一轮回答紧密衔接）。"
    )
    user_prompt = (
        f"【候选人简历】\n{resume_text[:3000]}\n\n"
        f"【对话历史】\n{history_text}\n\n"
        "请输出下一道面试题，并决定是否结束面试。"
        f"当前已完成：{current_round} 轮；达到 {MIN_INTERVIEW_ROUNDS} 轮以上后才允许 end=true。"
        "只返回 JSON：{\"end\": true|false, \"question\": \"...\"}"
    )

    try:
        raw = _ask_llm(user_prompt, system=system_prompt)
        data = _extract_json(raw)
    except HTTPException:
        data = {}

    should_end = bool(data.get("end"))
    next_question = str(data.get("question") or "").strip()

    # 兜底：在达到最小轮数之前，强制继续提问，避免一轮就结束
    if current_round < MIN_INTERVIEW_ROUNDS:
        should_end = False
        if not next_question:
            next_question = (
                "请继续补充：结合你简历中的具体项目或技能点，"
                "说明你在其中担任的角色、解决的关键问题、以及最终取得的量化成果。"
            )

    # 兜底：模型想继续但没给问题时自动生成简历相关问题
    if not should_end and not next_question:
        next_question = (
            "请继续展开说明：在你简历提到的某段经历中，"
            "你遇到的最具挑战的问题是什么？你具体做了哪些工作？最终结果如何？"
        )

    if not should_end:
        session["history"].append({"role": "ai", "content": next_question})
        session["rounds"] = current_round + 1

    return {
        "nextQuestion": next_question if not should_end else "",
        "isEnd": should_end,
    }


# --------------------- 接口 4：结束面试 / 打分 ---------------------
@router.post("/interview/end")
async def end_interview(body: _InterviewIdBody):
    """对整场面试打分并输出反馈"""
    interview_id = body.interviewId or body.resumeId
    if not interview_id or interview_id not in _interview_store:
        raise HTTPException(status_code=400, detail="interviewId 无效")
    session = _interview_store[interview_id]
    session["ended"] = True

    history_text = "\n".join(
        f"【{'面试官' if h['role'] == 'ai' else '候选人'}】{h['content']}"
        for h in session["history"]
    )

    system_prompt = (
        "你是一名资深的技术面试官。请对整场面试进行综合评价，给出分数与点评。"
        "只输出 JSON，不要任何额外文字。字段：score（0-100 的整数）；feedback（字符串，中文点评，200-400 字，涵盖优点、不足与改进建议）。"
    )
    user_prompt = (
        f"【候选人简历】\n{session['resume_text'][:2500]}\n\n"
        f"【对话记录】\n{history_text}\n\n"
        "请给出评分与点评。只返回 JSON：{\"score\": 85, \"feedback\": \"...\"}"
    )

    raw = _ask_llm(user_prompt, system=system_prompt)
    data = _extract_json(raw)

    try:
        score = int(data.get("score", 0))
    except (TypeError, ValueError):
        score = 0
    feedback = str(data.get("feedback") or "").strip() or "暂未生成有效点评"

    # 分数范围保护
    if score < 0:
        score = 0
    if score > 100:
        score = 100

    session["final_score"] = score
    session["final_feedback"] = feedback

    return {
        "score": score,
        "feedback": feedback,
    }


# --------------------- 接口 5：面试记录列表 ---------------------
@router.get("/interview/records")
async def get_interview_records():
    """返回内存中所有面试记录的简要信息"""
    records = []
    for iid, sess in _interview_store.items():
        records.append({
            "id": iid,
            "date": sess.get("created_at", ""),
            "score": sess.get("final_score"),
            "title": "AI 模拟面试",
            "ended": sess.get("ended", False),
        })
    # 按创建时间倒序
    records.sort(key=lambda r: r["date"], reverse=True)
    return {"records": records}


# --------------------- 接口 6：面试记录详情 ---------------------
@router.get("/interview/records/{interview_id}")
async def get_interview_record_detail(interview_id: str):
    if interview_id not in _interview_store:
        raise HTTPException(status_code=404, detail="面试记录不存在")
    sess = _interview_store[interview_id]

    # 为对话补一个简单 hh:mm 时间戳（相对创建时间）
    try:
        base_dt = datetime.fromisoformat(sess["created_at"])
    except Exception:  # noqa: BLE001
        base_dt = datetime.utcnow()

    conversation = []
    for idx, h in enumerate(sess["history"]):
        # 用创建时间顺序递增 1 分钟，避免依赖系统时间
        conversation.append({
            "role": "ai" if h["role"] == "ai" else "user",
            "content": h["content"],
            "timestamp": f"{str(base_dt.hour).zfill(2)}:{str((base_dt.minute + idx) % 60).zfill(2)}",
        })

    return {
        "id": interview_id,
        "date": sess["created_at"],
        "score": sess.get("final_score"),
        "conversation": conversation,
        "feedback": sess.get("final_feedback", ""),
    }


# 对外暴露依赖：路由实例 + get_llm
agent_router = router


@router.get("/ping")
async def agent_ping(_llm_dep=Depends(get_llm)):
    """调试接口：测试 LLM 是否已就绪"""
    return {"status": "ok", "model": "deepseek-v4-flash"}
