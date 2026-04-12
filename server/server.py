import grpc
from concurrent import futures
from proto_out import user_pb2_grpc
from proto_out import chat_pb2_grpc
from services.users import UserService
from services.chat import ChatService


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(
            UserService(), server
    )

    chat_pb2_grpc.add_ChatServiceServicer_to_server(
        ChatService(), server
    )
    server.add_insecure_port("[::]:5051")
    server.start()
    print("User gRPC server running on 5051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
