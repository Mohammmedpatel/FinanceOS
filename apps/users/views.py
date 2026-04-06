from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .models import User
from .serializers import (
    RegisterSerializer, UserSerializer,
    UpdateRoleSerializer, UpdateStatusSerializer
)
from .permissions import IsAdmin, IsActiveUser


class RegisterView(generics.CreateAPIView):
    """Register a new user. Open to all."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "message": "User registered successfully.",
                "user": UserSerializer(user).data
            },
            status=status.HTTP_201_CREATED
        )


class UserListView(generics.ListAPIView):
    """List all users. Admin only."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
    search_fields = ['email', 'username']
    ordering_fields = ['date_joined', 'role']


class UserDetailView(generics.RetrieveAPIView):
    """Get a single user. Admin only."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]


class MeView(APIView):
    """Get currently logged-in user's profile."""
    permission_classes = [IsActiveUser]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class UpdateRoleView(generics.UpdateAPIView):
    """Update a user's role. Admin only."""
    queryset = User.objects.all()
    serializer_class = UpdateRoleSerializer
    permission_classes = [IsAdmin]
    http_method_names = ['patch']

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Role updated.", "user": UserSerializer(instance).data}
        )


class UpdateStatusView(generics.UpdateAPIView):
    """Activate or deactivate a user. Admin only."""
    queryset = User.objects.all()
    serializer_class = UpdateStatusSerializer
    permission_classes = [IsAdmin]
    http_method_names = ['patch']

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        status_text = "activated" if instance.is_active else "deactivated"
        return Response(
            {"message": f"User {status_text}.", "user": UserSerializer(instance).data}
        )
