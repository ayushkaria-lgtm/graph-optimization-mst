# Generated migration for graphs app

import uuid
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="GraphWorkspace",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("workspace_id", models.UUIDField(db_index=True, default=uuid.uuid4, editable=False, unique=True)),
                ("name", models.CharField(default="Untitled Graph", max_length=255)),
                ("description", models.TextField(blank=True)),
                ("nodes", models.JSONField(default=list)),
                ("edges", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["-updated_at"],
                "verbose_name": "Graph Workspace",
                "verbose_name_plural": "Graph Workspaces",
            },
        ),
        migrations.CreateModel(
            name="WorkspaceVersion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("snapshot", models.JSONField(help_text="Snapshot: {nodes: [...], edges: [[u,v,w], ...]}")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("comment", models.CharField(blank=True, max_length=255)),
                ("workspace", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="versions", to="graphs.graphworkspace")),
            ],
            options={
                "ordering": ["-created_at"],
                "verbose_name": "Workspace Version",
                "verbose_name_plural": "Workspace Versions",
            },
        ),
    ]
