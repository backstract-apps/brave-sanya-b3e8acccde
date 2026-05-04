from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "email": email,
        "password": password,
        "created_at": created_at,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_app_user_analytics(
    request: Request,
    db: Session,
):

    query = db.query(models.AppUserAnalytics)

    app_user_analytics_all = query.all()
    app_user_analytics_all = (
        [new_data.to_dict() for new_data in app_user_analytics_all]
        if app_user_analytics_all
        else app_user_analytics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_all": app_user_analytics_all},
    }
    return res


async def get_app_user_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))

    app_user_analytics_one = query.first()

    app_user_analytics_one = (
        (
            app_user_analytics_one.to_dict()
            if hasattr(app_user_analytics_one, "to_dict")
            else vars(app_user_analytics_one)
        )
        if app_user_analytics_one
        else app_user_analytics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_one": app_user_analytics_one},
    }
    return res


async def post_app_user_analytics(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppUserAnalytics,
):
    id: Union[int, float] = raw_data.id
    session_id: str = raw_data.session_id
    action: str = raw_data.action
    version: str = raw_data.version
    timestamp: str = raw_data.timestamp
    user_agent: str = raw_data.user_agent
    locale: str = raw_data.locale
    location: str = raw_data.location
    referrer: str = raw_data.referrer
    pathname: str = raw_data.pathname
    href: str = raw_data.href
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "href": href,
        "action": action,
        "locale": locale,
        "version": version,
        "location": location,
        "pathname": pathname,
        "referrer": referrer,
        "timestamp": timestamp,
        "created_at": created_at,
        "session_id": session_id,
        "user_agent": user_agent,
    }
    new_app_user_analytics = models.AppUserAnalytics(**record_to_be_added)
    db.add(new_app_user_analytics)
    db.commit()
    db.refresh(new_app_user_analytics)
    app_user_analytics_inserted_record = new_app_user_analytics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "app_user_analytics_inserted_record": app_user_analytics_inserted_record
        },
    }
    return res


async def get_task_reminders(
    request: Request,
    db: Session,
):

    query = db.query(models.TaskReminders)

    task_reminders_all = query.all()
    task_reminders_all = (
        [new_data.to_dict() for new_data in task_reminders_all]
        if task_reminders_all
        else task_reminders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_all": task_reminders_all},
    }
    return res


async def get_task_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaskReminders)
    query = query.filter(and_(models.TaskReminders.id == id))

    task_reminders_one = query.first()

    task_reminders_one = (
        (
            task_reminders_one.to_dict()
            if hasattr(task_reminders_one, "to_dict")
            else vars(task_reminders_one)
        )
        if task_reminders_one
        else task_reminders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_one": task_reminders_one},
    }
    return res


async def post_task_reminders(
    request: Request,
    db: Session,
    raw_data: schemas.PostTaskReminders,
):
    id: Union[int, float] = raw_data.id
    task_id: Union[int, float] = raw_data.task_id
    remind_at: str = convert_to_datetime(raw_data.remind_at)
    is_sent: Union[int, float] = raw_data.is_sent
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "is_sent": is_sent,
        "task_id": task_id,
        "remind_at": remind_at,
        "created_at": created_at,
    }
    new_task_reminders = models.TaskReminders(**record_to_be_added)
    db.add(new_task_reminders)
    db.commit()
    db.refresh(new_task_reminders)
    task_reminders_inserted_record = new_task_reminders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_inserted_record": task_reminders_inserted_record},
    }
    return res


async def put_task_reminders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTaskRemindersId,
):
    id: Union[int, float] = raw_data.id
    task_id: Union[int, float] = raw_data.task_id
    remind_at: str = convert_to_datetime(raw_data.remind_at)
    is_sent: Union[int, float] = raw_data.is_sent
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.TaskReminders)
    query = query.filter(and_(models.TaskReminders.id == id))
    task_reminders_edited_record = query.first()

    if task_reminders_edited_record:
        for key, value in {
            "id": id,
            "is_sent": is_sent,
            "task_id": task_id,
            "remind_at": remind_at,
            "created_at": created_at,
        }.items():
            setattr(task_reminders_edited_record, key, value)

        db.commit()

        db.refresh(task_reminders_edited_record)

        task_reminders_edited_record = (
            task_reminders_edited_record.to_dict()
            if hasattr(task_reminders_edited_record, "to_dict")
            else vars(task_reminders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_edited_record": task_reminders_edited_record},
    }
    return res


async def delete_task_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaskReminders)
    query = query.filter(and_(models.TaskReminders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        task_reminders_deleted = record_to_delete.to_dict()
    else:
        task_reminders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_deleted": task_reminders_deleted},
    }
    return res


async def get_daily_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyStats)

    daily_stats_all = query.all()
    daily_stats_all = (
        [new_data.to_dict() for new_data in daily_stats_all]
        if daily_stats_all
        else daily_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_stats_all": daily_stats_all},
    }
    return res


async def get_daily_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyStats)
    query = query.filter(and_(models.DailyStats.id == id))

    daily_stats_one = query.first()

    daily_stats_one = (
        (
            daily_stats_one.to_dict()
            if hasattr(daily_stats_one, "to_dict")
            else vars(daily_stats_one)
        )
        if daily_stats_one
        else daily_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_stats_one": daily_stats_one},
    }
    return res


async def post_daily_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyStats,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    stat_date: str = convert_to_datetime(raw_data.stat_date)
    tasks_completed: Union[int, float] = raw_data.tasks_completed
    tasks_created: Union[int, float] = raw_data.tasks_created
    streak_day: Union[int, float] = raw_data.streak_day
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "stat_date": stat_date,
        "created_at": created_at,
        "streak_day": streak_day,
        "tasks_created": tasks_created,
        "tasks_completed": tasks_completed,
    }
    new_daily_stats = models.DailyStats(**record_to_be_added)
    db.add(new_daily_stats)
    db.commit()
    db.refresh(new_daily_stats)
    daily_stats_inserted_record = new_daily_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_stats_inserted_record": daily_stats_inserted_record},
    }
    return res


async def put_daily_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyStatsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    stat_date: str = convert_to_datetime(raw_data.stat_date)
    tasks_completed: Union[int, float] = raw_data.tasks_completed
    tasks_created: Union[int, float] = raw_data.tasks_created
    streak_day: Union[int, float] = raw_data.streak_day
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.DailyStats)
    query = query.filter(and_(models.DailyStats.id == id))
    daily_stats_edited_record = query.first()

    if daily_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "stat_date": stat_date,
            "created_at": created_at,
            "streak_day": streak_day,
            "tasks_created": tasks_created,
            "tasks_completed": tasks_completed,
        }.items():
            setattr(daily_stats_edited_record, key, value)

        db.commit()

        db.refresh(daily_stats_edited_record)

        daily_stats_edited_record = (
            daily_stats_edited_record.to_dict()
            if hasattr(daily_stats_edited_record, "to_dict")
            else vars(daily_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_stats_edited_record": daily_stats_edited_record},
    }
    return res


async def get_lists(
    request: Request,
    db: Session,
):

    query = db.query(models.Lists)

    lists_all = query.all()
    lists_all = (
        [new_data.to_dict() for new_data in lists_all] if lists_all else lists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_all": lists_all},
    }
    return res


async def get_lists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))

    lists_one = query.first()

    lists_one = (
        (lists_one.to_dict() if hasattr(lists_one, "to_dict") else vars(lists_one))
        if lists_one
        else lists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_one": lists_one},
    }
    return res


async def post_lists(
    request: Request,
    db: Session,
    raw_data: schemas.PostLists,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color: str = raw_data.color
    icon: str = raw_data.icon
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "icon": icon,
        "name": name,
        "color": color,
        "user_id": user_id,
        "position": position,
        "created_at_dt": created_at_dt,
    }
    new_lists = models.Lists(**record_to_be_added)
    db.add(new_lists)
    db.commit()
    db.refresh(new_lists)
    lists_inserted_record = new_lists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_inserted_record": lists_inserted_record},
    }
    return res


async def put_lists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color: str = raw_data.color
    icon: str = raw_data.icon
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))
    lists_edited_record = query.first()

    if lists_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "name": name,
            "color": color,
            "user_id": user_id,
            "position": position,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(lists_edited_record, key, value)

        db.commit()

        db.refresh(lists_edited_record)

        lists_edited_record = (
            lists_edited_record.to_dict()
            if hasattr(lists_edited_record, "to_dict")
            else vars(lists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_edited_record": lists_edited_record},
    }
    return res


async def delete_daily_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyStats)
    query = query.filter(and_(models.DailyStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_stats_deleted = record_to_delete.to_dict()
    else:
        daily_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_stats_deleted": daily_stats_deleted},
    }
    return res


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    theme: str = raw_data.theme
    default_list_id: Union[int, float] = raw_data.default_list_id
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    push_notifications_enabled: Union[int, float] = raw_data.push_notifications_enabled
    updated_at: str = convert_to_datetime(raw_data.updated_at)

    record_to_be_added = {
        "id": id,
        "theme": theme,
        "user_id": user_id,
        "updated_at": updated_at,
        "default_list_id": default_list_id,
        "notifications_enabled": notifications_enabled,
        "push_notifications_enabled": push_notifications_enabled,
    }
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    theme: str = raw_data.theme
    default_list_id: Union[int, float] = raw_data.default_list_id
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    push_notifications_enabled: Union[int, float] = raw_data.push_notifications_enabled
    updated_at: str = convert_to_datetime(raw_data.updated_at)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "updated_at": updated_at,
            "default_list_id": default_list_id,
            "notifications_enabled": notifications_enabled,
            "push_notifications_enabled": push_notifications_enabled,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def delete_lists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lists_deleted = record_to_delete.to_dict()
    else:
        lists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_deleted": lists_deleted},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    id: Union[int, float] = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    priority: str = raw_data.priority
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at: str = convert_to_datetime(raw_data.completed_at)
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "title": title,
        "status": status,
        "list_id": list_id,
        "position": position,
        "priority": priority,
        "description": description,
        "due_date_dt": due_date_dt,
        "completed_at": completed_at,
        "created_at_dt": created_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: Union[int, float] = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    priority: str = raw_data.priority
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at: str = convert_to_datetime(raw_data.completed_at)
    position: Union[int, float] = raw_data.position
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "list_id": list_id,
            "position": position,
            "priority": priority,
            "description": description,
            "due_date_dt": due_date_dt,
            "completed_at": completed_at,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res


async def put_app_user_analytics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppUserAnalyticsId,
):
    id: Union[int, float] = raw_data.id
    session_id: str = raw_data.session_id
    action: str = raw_data.action
    version: str = raw_data.version
    timestamp: str = raw_data.timestamp
    user_agent: str = raw_data.user_agent
    locale: str = raw_data.locale
    location: str = raw_data.location
    referrer: str = raw_data.referrer
    pathname: str = raw_data.pathname
    href: str = raw_data.href
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))
    app_user_analytics_edited_record = query.first()

    if app_user_analytics_edited_record:
        for key, value in {
            "id": id,
            "href": href,
            "action": action,
            "locale": locale,
            "version": version,
            "location": location,
            "pathname": pathname,
            "referrer": referrer,
            "timestamp": timestamp,
            "created_at": created_at,
            "session_id": session_id,
            "user_agent": user_agent,
        }.items():
            setattr(app_user_analytics_edited_record, key, value)

        db.commit()

        db.refresh(app_user_analytics_edited_record)

        app_user_analytics_edited_record = (
            app_user_analytics_edited_record.to_dict()
            if hasattr(app_user_analytics_edited_record, "to_dict")
            else vars(app_user_analytics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_edited_record": app_user_analytics_edited_record},
    }
    return res


async def delete_app_user_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_user_analytics_deleted = record_to_delete.to_dict()
    else:
        app_user_analytics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_deleted": app_user_analytics_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at": created_at,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSs5QG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICI2ODkwMWQ5OGExNzY0ZmUwOTU3ZDNhOWUzM2E5MWFkMiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJzaGl2YW0yMzQ1NjciLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3Nzg0Nzg5MjksICJleHBpcnlfdGltZSI6IDE3Nzg0Nzg5Mjl91om7wJVmKWn2ehu1eDWONEnclo-gTqn3eqphEumOs_it4sWM_BW93KpBcypsqNMKKx0XlMB-d_maDUXw_2IwBw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_fb8ce5b199544b099cbe45084a74b815",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """YH7uZOgnnNuirIv5Jg8N9cXUG26l6FmtJtFQcwAr-ig="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """YH7uZOgnnNuirIv5Jg8N9cXUG26l6FmtJtFQcwAr-ig="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """YH7uZOgnnNuirIv5Jg8N9cXUG26l6FmtJtFQcwAr-ig=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
