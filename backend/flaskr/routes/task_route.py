from flask_jwt_extended import jwt_required
from flask_smorest import Blueprint
from flask.views import MethodView
from flaskr.controllers.task_controller import TaskController
from flaskr.schemas.schema import TaskSchema, UpdateTaskSchema
from webargs import fields, validate
from webargs.flaskparser import parser

bp = Blueprint("tasks", __name__)


@bp.route("/tasks")
class Tasks(MethodView):
    @jwt_required()
    @bp.arguments(TaskSchema)
    @bp.response(201)
    def post(self, data):
        """Protected route (JWT Required)"""
        return TaskController.create(data)


@bp.route("/tasks/user")
class TasksOnUser(MethodView):
    @jwt_required()
    @bp.response(200, TaskSchema(many=True))
    def get(self):
        """Protected route (JWT Required)"""
        args = parser.parse({
            'q': fields.Str(required=False, missing=None),
            'status': fields.Str(required=False, missing=None, validate=validate.OneOf(['PENDING', 'IN_PROGRESS', 'COMPLETED'])),
            'tagId': fields.Int(required=False, missing=None),
            'due': fields.Str(required=False, missing=None, validate=validate.OneOf(['all', 'today', 'overdue', 'none'])),
            'sortBy': fields.Str(required=False, missing='created_at', validate=validate.OneOf(['created_at', 'due_date', 'priority'])),
            'sortDir': fields.Str(required=False, missing='desc', validate=validate.OneOf(['asc', 'desc'])),
        }, location='query')
        return TaskController.get_all_on_user(
            q=args.get('q'),
            status=args.get('status'),
            tag_id=args.get('tagId'),
            due=args.get('due'),
            sort_by=args.get('sortBy'),
            sort_dir=args.get('sortDir')
        )


@bp.route("/tasks/user/archived")
class ArchivedTasksOnUser(MethodView):
    @jwt_required()
    @bp.response(200, TaskSchema(many=True))
    def get(self):
        """Protected route (JWT Required) - Get archived tasks"""
        return TaskController.get_archived_on_user()


@bp.route("/tasks/<task_id>/toggle-archive")
class TaskToggleArchive(MethodView):
    @jwt_required()
    @bp.response(200)
    def patch(self, task_id):
        """Protected route (JWT Required) - Toggle archive status"""
        return TaskController.toggle_archive(task_id)


@bp.route("/tasks/<task_id>")
class TaskById(MethodView):
    @jwt_required()
    @bp.arguments(UpdateTaskSchema)
    @bp.response(200)
    def put(self, data, task_id):
        """Protected route (JWT Required)"""
        return TaskController.update(data, task_id)

    @jwt_required()
    @bp.response(204)
    def delete(self, task_id):
        """Protected route (JWT Required)"""
        return TaskController.delete(task_id)
