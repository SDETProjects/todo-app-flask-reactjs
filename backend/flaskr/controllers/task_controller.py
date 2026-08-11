from flask_jwt_extended import get_jwt_identity
from flask_smorest import abort
from sqlalchemy import select, and_, or_
from sqlalchemy.exc import NoResultFound, SQLAlchemyError
from flaskr.db import db
from flaskr.models.tag_model import TagModel
from flaskr.models.task_model import TaskModel, TaskStatus
from datetime import datetime, timezone, timedelta


class TaskController:
    @staticmethod
    def get_all_on_user(q=None, status=None, tag_id=None, due=None, sort_by='created_at', sort_dir='desc'):
        try:
            user_id = get_jwt_identity()

            query = db.session.query(
                TaskModel.id,
                TaskModel.title,
                TaskModel.content,
                TaskModel.status,
                TaskModel.priority,
                TaskModel.due_date,
                TaskModel.is_archived,
                TaskModel.created_at,
                TagModel.name.label("tag_name"),
            ).where(
                and_(
                    TaskModel.user_id == user_id,
                    TaskModel.is_archived == False
                )
            ).join(TagModel, TaskModel.tag_id == TagModel.id)

            if q:
                query = query.where(
                    or_(
                        TaskModel.title.ilike(f"%{q}%"),
                        TaskModel.content.ilike(f"%{q}%")
                    )
                )

            if status:
                query = query.where(TaskModel.status == status)

            if tag_id:
                query = query.where(TaskModel.tag_id == tag_id)

            if due:
                now = datetime.now(timezone.utc)
                start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
                start_of_tomorrow = start_of_today + timedelta(days=1)

                if due == 'today':
                    query = query.where(
                        and_(
                            TaskModel.due_date >= start_of_today,
                            TaskModel.due_date < start_of_tomorrow
                        )
                    )
                elif due == 'overdue':
                    query = query.where(
                        and_(
                            TaskModel.due_date < start_of_today,
                            TaskModel.status != TaskStatus.COMPLETED
                        )
                    )
                elif due == 'none':
                    query = query.where(TaskModel.due_date == None)

            sort_field_map = {
                'created_at': TaskModel.created_at,
                'due_date': TaskModel.due_date,
                'priority': TaskModel.priority,
            }
            sort_field = sort_field_map.get(sort_by, TaskModel.created_at)

            if sort_dir == 'asc':
                query = query.order_by(sort_field.asc())
            else:
                query = query.order_by(sort_field.desc())

            return query.all()
        except SQLAlchemyError:
            abort(500, message="Internal server error while fetching tasks on user")

    @staticmethod
    def get_archived_on_user():
        try:
            user_id = get_jwt_identity()

            return (
                db.session.query(
                    TaskModel.id,
                    TaskModel.title,
                    TaskModel.content,
                    TaskModel.status,
                    TaskModel.priority,
                    TaskModel.is_archived,
                    TaskModel.created_at,
                    TagModel.name.label("tag_name"),
                )
                .where(TaskModel.user_id == user_id)
                .where(TaskModel.is_archived == True)
                .join(TagModel, TaskModel.tag_id == TagModel.id)
                .all()
            )
        except SQLAlchemyError:
            abort(500, message="Internal server error while fetching archived tasks")

    @staticmethod
    def toggle_archive(task_id):
        try:
            user_id = get_jwt_identity()
            task = db.session.execute(
                select(TaskModel).where(
                    and_(TaskModel.id == task_id, TaskModel.user_id == user_id)
                )
            ).scalar_one()

            task.is_archived = not task.is_archived

            db.session.add(task)
            db.session.commit()
        except NoResultFound:
            abort(404, message="Task not found")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Internal server error while toggling archive status")

    @staticmethod
    def create(data):
        try:
            user_id = get_jwt_identity()

            if not data.get("title") or not data["title"].strip():
                abort(400, message="Title cannot be empty")

            create_data = {"user_id": user_id, **data}

            new_task = TaskModel(**create_data)

            db.session.add(new_task)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Internal server error while creating task")

    @staticmethod
    def update(data, task_id):
        try:
            user_id = get_jwt_identity()
            task = db.session.execute(
                select(TaskModel).where(
                    and_(TaskModel.id == task_id, TaskModel.user_id == user_id)
                )
            ).scalar_one()

            if not data.get("title") or not data["title"].strip():
                abort(400, message="Title cannot be empty")

            task.title = data["title"]
            task.content = data["content"]
            task.status = data["status"]
            task.priority = data["priority"]
            if "due_date" in data:
                task.due_date = data["due_date"]

            db.session.add(task)
            db.session.commit()
        except NoResultFound:
            abort(404, message="Task not found")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Internal server error while updating task")

    @staticmethod
    def delete(task_id):
        try:
            user_id = get_jwt_identity()
            task = db.session.execute(
                select(TaskModel).where(
                    and_(TaskModel.id == task_id, TaskModel.user_id == user_id)
                )
            ).scalar_one()

            db.session.delete(task)
            db.session.commit()
        except NoResultFound:
            abort(404, message="Task not found")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Internal server error while deleting task")
