from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppUserAnalytics(BaseModel):
    id: int
    session_id: str
    action: str
    version: Optional[str]=None
    timestamp: Any
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: Any


class ReadAppUserAnalytics(BaseModel):
    id: int
    session_id: str
    action: str
    version: Optional[str]=None
    timestamp: Any
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: Any
    class Config:
        from_attributes = True


class DailyStats(BaseModel):
    id: int
    user_id: int
    stat_date: str
    tasks_completed: int
    tasks_created: int
    streak_day: int
    created_at: Optional[str]=None


class ReadDailyStats(BaseModel):
    id: int
    user_id: int
    stat_date: str
    tasks_completed: int
    tasks_created: int
    streak_day: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Lists(BaseModel):
    id: int
    user_id: int
    name: str
    color: str
    icon: Optional[str]=None
    position: int
    created_at_dt: Optional[str]=None


class ReadLists(BaseModel):
    id: int
    user_id: int
    name: str
    color: str
    icon: Optional[str]=None
    position: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class TaskReminders(BaseModel):
    id: int
    task_id: int
    remind_at: str
    is_sent: int
    created_at: Optional[str]=None


class ReadTaskReminders(BaseModel):
    id: int
    task_id: int
    remind_at: str
    is_sent: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    id: int
    list_id: int
    title: str
    description: Optional[str]=None
    status: str
    priority: str
    due_date_dt: Optional[str]=None
    completed_at: Optional[str]=None
    position: int
    created_at_dt: Optional[str]=None


class ReadTasks(BaseModel):
    id: int
    list_id: int
    title: str
    description: Optional[str]=None
    status: str
    priority: str
    due_date_dt: Optional[str]=None
    completed_at: Optional[str]=None
    position: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    id: int
    user_id: int
    theme: str
    default_list_id: Optional[Union[int, float]]=None
    notifications_enabled: int
    push_notifications_enabled: int
    updated_at: Optional[str]=None


class ReadUserPreferences(BaseModel):
    id: int
    user_id: int
    theme: str
    default_list_id: Optional[Union[int, float]]=None
    notifications_enabled: int
    push_notifications_enabled: int
    updated_at: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None


class ReadUsers(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppUserAnalytics(BaseModel):
    id: Union[int, float] = Field(...)
    session_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    version: Optional[str]=None
    timestamp: str = Field(..., max_length=100)
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTaskReminders(BaseModel):
    id: Union[int, float] = Field(...)
    task_id: Union[int, float] = Field(...)
    remind_at: str = Field(..., max_length=100)
    is_sent: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutTaskRemindersId(BaseModel):
    id: Union[int, float] = Field(...)
    task_id: Union[int, float] = Field(...)
    remind_at: str = Field(..., max_length=100)
    is_sent: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyStats(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    stat_date: str = Field(..., max_length=100)
    tasks_completed: Union[int, float] = Field(...)
    tasks_created: Union[int, float] = Field(...)
    streak_day: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyStatsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    stat_date: str = Field(..., max_length=100)
    tasks_completed: Union[int, float] = Field(...)
    tasks_created: Union[int, float] = Field(...)
    streak_day: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostLists(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    color: str = Field(..., max_length=20)
    icon: Optional[str]=None
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutListsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    color: str = Field(..., max_length=20)
    icon: Optional[str]=None
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPreferences(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    theme: str = Field(..., max_length=20)
    default_list_id: Optional[Union[int, float]]=None
    notifications_enabled: Union[int, float] = Field(...)
    push_notifications_enabled: Union[int, float] = Field(...)
    updated_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    theme: str = Field(..., max_length=20)
    default_list_id: Optional[Union[int, float]]=None
    notifications_enabled: Union[int, float] = Field(...)
    push_notifications_enabled: Union[int, float] = Field(...)
    updated_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    id: Union[int, float] = Field(...)
    list_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=20)
    priority: str = Field(..., max_length=10)
    due_date_dt: Optional[str]=None
    completed_at: Optional[str]=None
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: Union[int, float] = Field(...)
    list_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=20)
    priority: str = Field(..., max_length=10)
    due_date_dt: Optional[str]=None
    completed_at: Optional[str]=None
    position: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppUserAnalyticsId(BaseModel):
    id: Union[int, float] = Field(...)
    session_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    version: Optional[str]=None
    timestamp: str = Field(..., max_length=100)
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppUserAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_user_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTaskRemindersIdQueryParams(BaseModel):
    """Query parameter validation for get_task_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTaskRemindersIdQueryParams(BaseModel):
    """Query parameter validation for delete_task_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListsIdQueryParams(BaseModel):
    """Query parameter validation for get_lists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListsIdQueryParams(BaseModel):
    """Query parameter validation for delete_lists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppUserAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_user_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
