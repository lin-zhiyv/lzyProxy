from django.db import models
from django.contrib.auth.models import User

class CaptureTask(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=255, default='未命名任务')
    port = models.IntegerField()
    status = models.CharField(max_length=20, default='stopped')
    process_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Task {self.id} - {self.name} - Port {self.port} - {self.status}"

class SavedRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    task = models.ForeignKey(CaptureTask, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, default='未命名请求')
    request_url = models.TextField()
    request_method = models.CharField(max_length=10)
    request_headers = models.TextField()
    request_body = models.TextField(blank=True, null=True)
    response_status = models.IntegerField(blank=True, null=True)
    response_headers = models.TextField(blank=True, null=True)
    response_body = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Request {self.id} - {self.request_method} {self.request_url}"

class InterceptRule(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=255)
    conditions = models.TextField()
    actions = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Rule {self.id} - {self.name}"

class WeakNetworkConfig(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    loss_rate = models.FloatField(default=0)
    delay_ms = models.IntegerField(default=0)
    upload_speed = models.IntegerField(default=0)
    download_speed = models.IntegerField(default=0)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Weak Network Config {self.id}"

