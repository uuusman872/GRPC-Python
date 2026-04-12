import grpc
import time
from concurrent import futures
from databases.db import SessionLocal
from proto_out import chat_pb2, chat_pb2_grpc
from databases.models.chats import Chats


class ChatService(chat_pb2_grpc.ChatServiceServicer):

    def SendMessage(self, request, context):
        db = SessionLocal()
        msg = Chats(
            sender_id=request.sender_id,
            receiver_id=request.receiver_id,
            content=request.content,
            timestamp=int(time.time())
        )

        db.add(msg)
        db.commit()
        db.refresh(msg)
        db.close()


        return chat_pb2.MessageResponse(
            message=chat_pb2.Message(
                id=msg.id,
                sender_id=msg.sender_id,
                receiver_id=msg.receiver_id,
                content=msg.content,
                timestamp=msg.timestamp
            )
        )
    
    def StreamMessage(self, request, context):
        db = SessionLocal()
        messages = db.query(Chats).filter(
            ((Chats.sender_id == request.user1) &
             (Chats.receiver_id == request.user2)) |
            ((Chats.sender_id == request.user2) &
             (Chats.receiver_id == request.user1))
        ).all()

        for msg in messages:
            yield chat_pb2.MessageResponse(
                message=chat_pb2.Message(
                    id=msg.id,
                    sender_id=msg.sender_id,
                    receiver_id=msg.receiver_id,
                    content=msg.content,
                    timestamp=msg.timestamp
                )
            )

        db.close()

    def SendBulkMessage(self, request_iterator, context):
        db = SessionLocal()
        count = 0
        for req in request_iterator:
            msg = Chats(
                sender_id=req.sender_id,
                receiver_id=req.receiver_id,
                content=req.content,
                timestamp=int(time.time())
            )
            db.add(msg)
            count += 1 
        db.commit()
        db.close()

        return chat_pb2.MessageCount(count=count)


    def ChatStream(self, request_iterator, context):
        db = SessionLocal()

        for req in request_iterator:
            msg = Chats(
                sender_id=req.sender_id,
                receiver_id=req.receiver_id,
                content=req.content,
                timestamp=int(time.time())
            )

            db.add(msg)
            db.commit()
            db.refresh(msg)
            yield chat_pb2.MessageResponse(
                message=chat_pb2.Message(
                    id=msg.id,
                    sender_id=msg.sender_id,
                    receiver_id=msg.receiver_id,
                    content=msg.content,
                    timestamp=msg.timestamp
                )
            )
        
        db.close()



