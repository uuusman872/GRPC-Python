import grpc
from proto_out import user_pb2, user_pb2_grpc


channel = grpc.insecure_channel("localhost:5051")
stub = user_pb2_grpc.UserServiceStub(channel)

response = stub.CreateUser(
    user_pb2.CreateUserRequest(
        username="john",
        email="john@test.com",
        password="123456"
    )
)


print(response)



users = stub.ListUser(user_pb2.ListUserRequest())
print(users)



user = stub.GetUser(
    user_pb2.GetUserRequest(
        id=1
    )
)
print(user)