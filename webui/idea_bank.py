"""Persistent Idea Bank and short-video Idea Generator view for the WebUI."""

from __future__ import annotations

from datetime import datetime
import json
import os
import time
from typing import Callable
from uuid import uuid4

import streamlit as st
from loguru import logger

from app.services import llm
from app.utils import utils

IDEA_BANK_FILENAME = "idea_bank.json"


def _idea_bank_path() -> str:
    return os.path.join(utils.storage_dir("ideas", create=True), IDEA_BANK_FILENAME)


def load_idea_bank() -> dict:
    path = _idea_bank_path()
    if not os.path.isfile(path):
        return {"last_niche": "", "ideas": []}
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            return {"last_niche": "", "ideas": []}
        ideas = data.get("ideas")
        if not isinstance(ideas, list):
            ideas = []
        return {
            "last_niche": str(data.get("last_niche") or "").strip(),
            "ideas": [item for item in ideas if isinstance(item, dict)],
        }
    except Exception as exc:
        logger.warning(f"failed to load idea bank ({path}): {exc}")
        return {"last_niche": "", "ideas": []}


def save_idea_bank(data: dict) -> str:
    path = _idea_bank_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    payload = {
        "last_niche": str(data.get("last_niche") or "").strip(),
        "ideas": list(data.get("ideas") or []),
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)
    return path


def add_ideas(niche: str, generated_items: list[dict]) -> list[dict]:
    bank = load_idea_bank()
    clean_niche = str(niche or "").strip()
    if clean_niche:
        bank["last_niche"] = clean_niche

    existing_keys = {
        str(item.get("topic") or "").strip().lower()
        for item in bank["ideas"]
        if item.get("topic")
    }
    now = time.time()
    added: list[dict] = []
    for item in generated_items:
        topic = str(item.get("topic") or "").strip()
        if not topic or topic.lower() in existing_keys:
            continue
        existing_keys.add(topic.lower())
        record = {
            "id": str(uuid4()),
            "topic": topic,
            "hook": str(item.get("hook") or "").strip(),
            "niche": clean_niche,
            "angle": str(item.get("angle") or "Misto").strip() or "Misto",
            "status": "new",
            "created_at": now,
        }
        added.append(record)

    if added:
        bank["ideas"] = added + bank["ideas"]
    save_idea_bank(bank)
    return added


def set_idea_status(idea_id: str, status: str) -> bool:
    if status not in {"new", "used"}:
        return False
    bank = load_idea_bank()
    updated = False
    for item in bank["ideas"]:
        if item.get("id") == idea_id:
            item["status"] = status
            updated = True
            break
    if updated:
        save_idea_bank(bank)
    return updated


def delete_idea(idea_id: str) -> bool:
    bank = load_idea_bank()
    before = len(bank["ideas"])
    bank["ideas"] = [item for item in bank["ideas"] if item.get("id") != idea_id]
    if len(bank["ideas"]) != before:
        save_idea_bank(bank)
        return True
    return False


def recent_niches(bank: dict, limit: int = 8) -> list[str]:
    seen: set[str] = set()
    niches: list[str] = []
    candidates = [bank.get("last_niche")] + [
        item.get("niche") for item in bank.get("ideas", [])
    ]
    for raw in candidates:
        niche = str(raw or "").strip()
        if not niche:
            continue
        key = niche.lower()
        if key in seen:
            continue
        seen.add(key)
        niches.append(niche)
        if len(niches) >= limit:
            break
    return niches


def collect_existing_topics(
    bank: dict, library_tasks: list[dict] | None = None
) -> list[str]:
    seen: set[str] = set()
    topics: list[str] = []
    raw_sources: list[str] = []
    for item in bank.get("ideas", []):
        raw_sources.append(str(item.get("topic") or ""))
    for task in library_tasks or []:
        raw_sources.append(str(task.get("video_subject") or ""))
        seo = task.get("seo_description") or {}
        if isinstance(seo, dict):
            raw_sources.append(str(seo.get("title") or ""))
    for raw in raw_sources:
        text = raw.strip()
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        topics.append(text)
    return topics


def format_idea_as_subject(idea: dict) -> str:
    topic = str(idea.get("topic") or "").strip()
    hook = str(idea.get("hook") or "").strip()
    if topic and hook:
        return f"{topic}\nGancho inicial: {hook}"
    return topic or hook


def _format_created_at(ts: float | None) -> str:
    if not ts:
        return "-"
    try:
        return datetime.fromtimestamp(float(ts)).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return "-"


def render_idea_bank(
    *,
    on_use_idea_fn: Callable[[str], None],
    library_tasks_fn: Callable[[], list[dict]],
    default_language: str = "pt-BR",
) -> None:
    bank = load_idea_bank()
    niches = recent_niches(bank)

    st.markdown("### Banco de Ideias de Vídeos")
    st.caption(
        "Gere lotes de ideias com gancho inicial para TikTok, Kwai, YouTube Shorts e Instagram sem repetir temas já salvos ou produzidos."
    )

    # Apply quick-pick niche selection before instantiating the text_input widget.
    pending_niche = st.session_state.pop("idea_bank_pending_niche", None)
    if pending_niche is not None:
        st.session_state["idea_bank_niche_input"] = pending_niche
    elif "idea_bank_niche_input" not in st.session_state and bank.get("last_niche"):
        st.session_state["idea_bank_niche_input"] = bank["last_niche"]

    with st.container(border=True):
        st.markdown("##### Gerar novas ideias")

        if niches:
            st.caption("Nichos recentes:")
            chip_cols = st.columns(min(len(niches), 6), gap="small")
            for idx, niche_label in enumerate(niches[:6]):
                if chip_cols[idx].button(
                    niche_label,
                    key=f"idea_niche_chip_{idx}",
                    type="secondary",
                    use_container_width=True,
                ):
                    st.session_state["idea_bank_pending_niche"] = niche_label
                    st.rerun()

        form_cols = st.columns([2.6, 1.3, 0.9, 1.1], vertical_alignment="bottom")
        niche_value = form_cols[0].text_input(
            "Nicho / Assunto geral",
            key="idea_bank_niche_input",
            placeholder="Ex.: finanças pessoais, receitas fit rápidas, curiosidades históricas...",
        )
        angle_value = form_cols[1].selectbox(
            "Formato / Ângulo",
            options=list(llm.IDEA_ANGLES),
            key="idea_bank_angle_select",
        )
        count_value = form_cols[2].selectbox(
            "Quantidade",
            options=[5, 6, 8, 10],
            index=1,
            key="idea_bank_count_select",
        )
        generate_clicked = form_cols[3].button(
            "Gerar Ideias",
            key="idea_bank_generate_btn",
            type="primary",
            icon=":material/auto_awesome:",
            use_container_width=True,
        )

        if generate_clicked:
            clean_niche = (niche_value or "").strip()
            if not clean_niche:
                st.warning("Informe um nicho ou assunto geral para gerar ideias.")
            else:
                with st.spinner("Gerando ideias inéditas de vídeos..."):
                    try:
                        library_tasks = library_tasks_fn()
                        existing_topics = collect_existing_topics(bank, library_tasks)
                        language = (default_language or "").strip() or "auto"
                        generated = llm.generate_video_ideas(
                            niche=clean_niche,
                            angle=angle_value,
                            count=int(count_value),
                            language=language,
                            existing_topics=existing_topics,
                        )
                        added = add_ideas(clean_niche, generated)
                        if added:
                            st.toast(f"{len(added)} nova(s) ideia(s) salva(s) no Banco de Ideias!")
                            st.rerun()
                        else:
                            st.info("Todas as ideias retornadas já existiam no banco. Tente novamente.")
                    except Exception as exc:
                        logger.warning(f"failed to generate video ideas in WebUI: {exc}")
                        st.error(f"Erro ao gerar ideias: {exc}")

    ideas = bank.get("ideas", [])
    new_count = sum(1 for item in ideas if item.get("status", "new") == "new")
    used_count = sum(1 for item in ideas if item.get("status") == "used")

    filter_cols = st.columns([1.6, 2.4], vertical_alignment="bottom")
    status_options = {
        "new": f"Novas ({new_count})",
        "used": f"Usadas ({used_count})",
        "all": f"Todas ({len(ideas)})",
    }
    selected_status = filter_cols[0].radio(
        "Filtrar por status",
        options=["new", "used", "all"],
        format_func=lambda key: status_options[key],
        horizontal=True,
        key="idea_bank_status_filter",
    )
    search_query = filter_cols[1].text_input(
        "Buscar no Banco de Ideias",
        key="idea_bank_search_query",
        placeholder="Filtrar por tema, gancho, nicho ou formato...",
    ).strip().lower()

    visible_ideas = []
    for item in ideas:
        item_status = item.get("status", "new")
        if selected_status != "all" and item_status != selected_status:
            continue
        if search_query:
            haystack = " ".join(
                [
                    str(item.get("topic") or ""),
                    str(item.get("hook") or ""),
                    str(item.get("niche") or ""),
                    str(item.get("angle") or ""),
                ]
            ).lower()
            if search_query not in haystack:
                continue
        visible_ideas.append(item)

    if not ideas:
        st.info("Seu Banco de Ideias está vazio. Informe um nicho acima e clique em **Gerar Ideias**.")
        return

    if not visible_ideas:
        st.info("Nenhuma ideia encontrada para esse filtro.")
        return

    for item in visible_ideas:
        idea_id = str(item.get("id") or "")
        topic = str(item.get("topic") or "").strip()
        hook = str(item.get("hook") or "").strip()
        niche_tag = str(item.get("niche") or "").strip()
        angle_tag = str(item.get("angle") or "").strip()
        status = item.get("status", "new")
        status_label = "Nova" if status == "new" else "Usada"

        with st.container(border=True):
            info_col, actions_col = st.columns([3.4, 1.4], vertical_alignment="center", gap="medium")
            with info_col:
                st.markdown(f"**{topic}**")
                if hook:
                    st.markdown(f"🎣 *Gancho:* {hook}")
                meta_parts = [part for part in (niche_tag, angle_tag, status_label, _format_created_at(item.get("created_at"))) if part]
                st.caption(" · ".join(meta_parts))

            with actions_col:
                if st.button(
                    "Usar este tema",
                    key=f"idea_use_{idea_id}",
                    type="primary" if status == "new" else "secondary",
                    icon=":material/arrow_forward:",
                    use_container_width=True,
                ):
                    set_idea_status(idea_id, "used")
                    on_use_idea_fn(format_idea_as_subject(item))

                sub_cols = st.columns(2, gap="small")
                next_status = "used" if status == "new" else "new"
                toggle_label = "Usada" if status == "new" else "Reabrir"
                if sub_cols[0].button(
                    toggle_label,
                    key=f"idea_toggle_{idea_id}",
                    type="secondary",
                    use_container_width=True,
                ):
                    set_idea_status(idea_id, next_status)
                    st.rerun()
                if sub_cols[1].button(
                    "Apagar",
                    key=f"idea_del_{idea_id}",
                    type="secondary",
                    icon=":material/delete:",
                    use_container_width=True,
                ):
                    delete_idea(idea_id)
                    st.rerun()
