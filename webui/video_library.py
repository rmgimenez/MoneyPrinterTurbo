"""Dedicated Video Library view for browsing, copying texts, downloading, and deleting Tasks."""

from __future__ import annotations

from datetime import datetime
import json
import math
import mimetypes
import os
import re
from typing import Callable

import streamlit as st
from loguru import logger

from app.services import llm
from app.services import state as sm
from app.services import task as tm
from app.utils import utils

LIBRARY_PAGE_SIZE = 6
_FINAL_VIDEO_PATTERN = re.compile(
    r"^final-(?P<index>\d+)\.(?P<extension>mp4|mov|mkv|webm)$",
    re.IGNORECASE,
)


def list_final_videos(task_path: str) -> list[str]:
    """Return all Final Video files (`final-<n>.<ext>`) in a Task folder, ordered by index."""
    try:
        entries = os.listdir(task_path)
    except OSError:
        return []

    found: list[tuple[int, str]] = []
    for name in entries:
        match = _FINAL_VIDEO_PATTERN.fullmatch(name)
        if not match:
            continue
        full_path = os.path.join(task_path, name)
        if os.path.isfile(full_path):
            found.append((int(match.group("index")), full_path))

    found.sort(key=lambda item: item[0])
    return [path for _, path in found]


def _read_script_json(task_path: str) -> dict:
    script_file = os.path.join(task_path, "script.json")
    if not os.path.isfile(script_file):
        return {}
    try:
        with open(script_file, encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        logger.warning(f"failed to read script.json in library ({script_file}): {exc}")
        return {}


def list_library_tasks() -> list[dict]:
    """
    Scan `storage/tasks/` and return Tasks that have at least one Final Video,
    ordered from most recent to oldest.
    """
    tasks_root = utils.task_dir()
    if not os.path.isdir(tasks_root):
        return []

    try:
        entries = [entry for entry in os.scandir(tasks_root) if entry.is_dir()]
    except OSError as exc:
        logger.warning(f"failed to scan tasks directory for Video Library: {exc}")
        return []

    items: list[dict] = []
    for entry in entries:
        task_id = entry.name
        task_path = entry.path
        final_videos = list_final_videos(task_path)
        if not final_videos:
            continue

        try:
            mtime = max(
                os.path.getmtime(video_path) for video_path in final_videos
            )
        except OSError:
            try:
                mtime = entry.stat().st_mtime
            except OSError:
                mtime = 0.0

        script_payload = _read_script_json(task_path)
        params_data = (
            script_payload.get("params")
            if isinstance(script_payload.get("params"), dict)
            else {}
        )
        subject = str(
            params_data.get("video_subject")
            or script_payload.get("subject")
            or ""
        ).strip()
        script_text = str(
            script_payload.get("script")
            or params_data.get("video_script")
            or ""
        ).strip()
        language = str(params_data.get("video_language") or "").strip() or "auto"
        seo_description = llm.load_task_seo_description(task_id)

        items.append(
            {
                "task_id": task_id,
                "task_path": task_path,
                "final_videos": final_videos,
                "mtime": mtime,
                "video_subject": subject or task_id,
                "script": script_text,
                "video_language": language,
                "seo_description": seo_description,
            }
        )

    items.sort(key=lambda item: item["mtime"], reverse=True)
    return items


def filter_library_tasks(tasks: list[dict], query: str) -> list[dict]:
    needle = (query or "").strip().lower()
    if not needle:
        return tasks

    matched = []
    for task in tasks:
        seo = task.get("seo_description") or {}
        haystack = " ".join(
            [
                str(task.get("task_id") or ""),
                str(task.get("video_subject") or ""),
                str(task.get("script") or ""),
                str(seo.get("title") or ""),
                str(seo.get("description") or ""),
                " ".join(str(tag) for tag in (seo.get("hashtags") or [])),
            ]
        ).lower()
        if needle in haystack:
            matched.append(task)
    return matched


def _is_task_running(task_id: str, active_task_ids: set[str]) -> bool:
    if task_id in active_task_ids:
        return True
    try:
        runtime_task = sm.state.get_task(task_id)
    except Exception:
        return False
    return bool(runtime_task and tm.is_task_busy(runtime_task))


def _format_timestamp(mtime: float) -> str:
    if not mtime:
        return "-"
    try:
        return datetime.fromtimestamp(mtime).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return "-"


def render_video_library(
    *,
    delete_task_fn: Callable[[str, str, int | None], bool],
    render_seo_panel_fn: Callable[..., None],
    build_download_name_fn: Callable[[str | None, int, int], str],
    active_task_ids: set[str] | None = None,
) -> None:
    active_ids = set(active_task_ids or ())
    all_tasks = list_library_tasks()

    header_col, refresh_col = st.columns([5, 1], vertical_alignment="center")
    with header_col:
        st.markdown("### Biblioteca de Vídeos")
        st.caption(
            f"{len(all_tasks)} tarefa(s) com vídeo final pronto para assistir, copiar textos, baixar ou apagar."
        )
    with refresh_col:
        if st.button(
            "Atualizar",
            key="library_refresh_button",
            icon=":material/refresh:",
            use_container_width=True,
        ):
            st.rerun()

    search_query = st.text_input(
        "Buscar por tema, roteiro, título ou hashtag",
        key="library_search_query",
        placeholder="Digite palavras-chave para filtrar...",
    )

    filtered_tasks = filter_library_tasks(all_tasks, search_query)

    if not all_tasks:
        st.info("Nenhum vídeo final encontrado ainda. Gere seu primeiro vídeo na aba **Gerar Vídeo**.")
        return

    if not filtered_tasks:
        st.info("Nenhuma tarefa encontrada para essa busca.")
        return

    total_pages = max(1, math.ceil(len(filtered_tasks) / LIBRARY_PAGE_SIZE))
    current_page = int(st.session_state.get("library_page", 1) or 1)
    if current_page < 1:
        current_page = 1
    elif current_page > total_pages:
        current_page = total_pages
    st.session_state["library_page"] = current_page

    start_idx = (current_page - 1) * LIBRARY_PAGE_SIZE
    page_tasks = filtered_tasks[start_idx : start_idx + LIBRARY_PAGE_SIZE]

    if total_pages > 1:
        nav_cols = st.columns([1, 2, 1], vertical_alignment="center")
        if nav_cols[0].button(
            "Anterior",
            key="library_prev_top",
            disabled=current_page <= 1,
            icon=":material/chevron_left:",
            use_container_width=True,
        ):
            st.session_state["library_page"] = current_page - 1
            st.rerun()
        nav_cols[1].markdown(
            f"<div style='text-align:center'>Página <strong>{current_page}</strong> de <strong>{total_pages}</strong> ({len(filtered_tasks)} tarefas)</div>",
            unsafe_allow_html=True,
        )
        if nav_cols[2].button(
            "Próxima",
            key="library_next_top",
            disabled=current_page >= total_pages,
            icon=":material/chevron_right:",
            use_container_width=True,
        ):
            st.session_state["library_page"] = current_page + 1
            st.rerun()

    confirm_delete_id = st.session_state.get("library_confirm_delete_task_id")

    for task in page_tasks:
        task_id = task["task_id"]
        task_path = task["task_path"]
        final_videos = task["final_videos"]
        subject = task["video_subject"]
        script_text = task["script"]
        is_running = _is_task_running(task_id, active_ids)

        with st.container(border=True):
            meta_cols = st.columns([4, 1.4], vertical_alignment="center")
            with meta_cols[0]:
                st.markdown(f"#### {subject}")
                video_word = "vídeo" if len(final_videos) == 1 else "vídeos"
                st.caption(
                    f"{_format_timestamp(task['mtime'])} · {len(final_videos)} {video_word} · ID: `{task_id}`"
                )
            with meta_cols[1]:
                if is_running:
                    st.button(
                        "Em andamento",
                        key=f"lib_delete_disabled_{task_id}",
                        disabled=True,
                        icon=":material/hourglass_top:",
                        use_container_width=True,
                    )
                elif confirm_delete_id != task_id:
                    if st.button(
                        "Apagar",
                        key=f"lib_delete_req_{task_id}",
                        type="secondary",
                        icon=":material/delete:",
                        use_container_width=True,
                    ):
                        st.session_state["library_confirm_delete_task_id"] = task_id
                        st.rerun()

            if confirm_delete_id == task_id and not is_running:
                st.warning(
                    "Confirmar exclusão permanente? Isso apagará todos os vídeos finais, "
                    "arquivos temporários, roteiro e descrição SEO desta tarefa."
                )
                confirm_cols = st.columns([1, 1, 2])
                if confirm_cols[0].button(
                    "Confirmar exclusão",
                    key=f"lib_delete_confirm_{task_id}",
                    type="primary",
                    icon=":material/delete_forever:",
                    use_container_width=True,
                ):
                    deleted = delete_task_fn(task_id, task_path, None)
                    st.session_state.pop("library_confirm_delete_task_id", None)
                    if deleted:
                        preview_file = st.session_state.get("task_preview_video_file") or ""
                        if preview_file and os.path.abspath(preview_file).startswith(
                            os.path.abspath(task_path) + os.sep
                        ):
                            st.session_state.pop("task_preview_video_file", None)
                        st.toast("Tarefa apagada com sucesso.")
                        st.rerun()
                    else:
                        st.error(
                            "Não foi possível apagar a tarefa (verifique se algum arquivo está em uso ou se a tarefa está em andamento)."
                        )
                if confirm_cols[1].button(
                    "Cancelar",
                    key=f"lib_delete_cancel_{task_id}",
                    use_container_width=True,
                ):
                    st.session_state.pop("library_confirm_delete_task_id", None)
                    st.rerun()

            left_col, right_col = st.columns([1.05, 1.35], gap="large")

            with left_col:
                for video_index, video_path in enumerate(final_videos):
                    if len(final_videos) > 1:
                        st.caption(f"Vídeo {video_index + 1}")
                    st.video(video_path)
                    download_name = build_download_name_fn(
                        subject,
                        video_index + 1,
                        len(final_videos),
                        task_id=task_id,
                        task=task,
                        seo_description=task.get("seo_description"),
                        script=script_text,
                        extension=os.path.splitext(video_path)[1].lstrip(".") or "mp4",
                    )
                    download_label = (
                        "Baixar Vídeo"
                        if len(final_videos) == 1
                        else f"Baixar Vídeo {video_index + 1}"
                    )
                    try:
                        with open(video_path, "rb") as video_file:
                            st.download_button(
                                download_label,
                                data=video_file,
                                file_name=download_name,
                                mime=mimetypes.guess_type(video_path)[0] or "video/mp4",
                                key=f"lib_download_{task_id}_{video_index}",
                                icon=":material/download:",
                                on_click="ignore",
                                use_container_width=True,
                            )
                    except OSError as exc:
                        logger.warning(f"failed to open video for download ({video_path}): {exc}")
                        st.warning("Arquivo de vídeo indisponível.")

            with right_col:
                render_seo_panel_fn(
                    task_id,
                    task=task,
                    key_prefix=f"lib_{task_id}",
                )
                with st.expander("Roteiro (Script)", expanded=False):
                    if script_text:
                        st.code(script_text, language=None)
                    else:
                        st.caption("Nenhum roteiro salvo para esta tarefa.")

    if total_pages > 1:
        nav_bottom = st.columns([1, 2, 1], vertical_alignment="center")
        if nav_bottom[0].button(
            "Anterior",
            key="library_prev_bottom",
            disabled=current_page <= 1,
            icon=":material/chevron_left:",
            use_container_width=True,
        ):
            st.session_state["library_page"] = current_page - 1
            st.rerun()
        nav_bottom[1].markdown(
            f"<div style='text-align:center'>Página <strong>{current_page}</strong> de <strong>{total_pages}</strong></div>",
            unsafe_allow_html=True,
        )
        if nav_bottom[2].button(
            "Próxima",
            key="library_next_bottom",
            disabled=current_page >= total_pages,
            icon=":material/chevron_right:",
            use_container_width=True,
        ):
            st.session_state["library_page"] = current_page + 1
            st.rerun()
