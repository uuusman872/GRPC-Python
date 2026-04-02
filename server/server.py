import grpc
from concurrent import futures
from proto_out import user_pb2, user_pb2_grpc

from databases.db import SessionLocal
from databases.models.users import User



class UserService(user_pb2_grpc.UserServiceServicer):

    def CreateUser(self, request, context):
        db = SessionLocal()

        user = User(
            username=request.username,
            email=request.email,
            password=request.password,
            first_name=request.first_name,
            last_name=request.last_name,
            age=request.age
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        db.close()

        return user_pb2.UserResponse(
            user=user_pb2.User(
                id=user.id,
                first_name=user.first_name or "",
                last_name=user.last_name or "",
                email=user.email,
                password=user.password,
                age=user.age or 0,
                username=user.username,
            )
        )
    
    def ListUser(self, request, context):
        db = SessionLocal()
        users = db.query(User).all()
        db.close()
        return user_pb2.ListUserResponse(
            user=[
                user_pb2.User(
                    username=u.username,
                    email=u.email,
                    password=u.password,
                    first_name=u.first_name,
                    last_name=u.last_name,
                    age=u.age
                ) for u in users
            ]
        )
    
    def GetUser(self, request, context):
        db = SessionLocal()
        user = db.query(User).filter(User.id == request.id).first()
        db.close()
        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            return user_pb2.UserResponse()
        
        return user_pb2.UserResponse(
            user=user_pb2.User(
                id=user.id,
                first_name=user.first_name or "",
                last_name=user.last_name or "",
                email=user.email,
                password=user.password,
                age=user.age or 0,
                username=user.username,
            )
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(
            UserService(), server
        )

    server.add_insecure_port("[::]:5051")
    server.start()
    print("User gRPC server running on 5051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
