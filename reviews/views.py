from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReviewCommentForm, ReviewTaskForm
from .models import ReviewTask


@login_required
def task_list(request):
    query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()
    priority_filter = request.GET.get("priority", "").strip()

    tasks = ReviewTask.objects.select_related("author", "reviewer").annotate(
        comment_count=Count("comments")
    )

    if query:
        tasks = tasks.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(branch_name__icontains=query)
        )

    if status_filter in dict(ReviewTask.Status.choices):
        tasks = tasks.filter(status=status_filter)

    if priority_filter in dict(ReviewTask.Priority.choices):
        tasks = tasks.filter(priority=priority_filter)

    all_tasks = ReviewTask.objects.all()
    stats = {
        "total": all_tasks.count(),
        "pending": all_tasks.filter(status=ReviewTask.Status.PENDING).count(),
        "in_review": all_tasks.filter(status=ReviewTask.Status.IN_REVIEW).count(),
        "approved": all_tasks.filter(status=ReviewTask.Status.APPROVED).count(),
    }

    context = {
        "tasks": tasks,
        "stats": stats,
        "query": query,
        "status_filter": status_filter,
        "priority_filter": priority_filter,
        "status_choices": ReviewTask.Status.choices,
        "priority_choices": ReviewTask.Priority.choices,
    }
    return render(request, "reviews/task_list.html", context)


@login_required
def task_detail(request, pk: int):
    task = get_object_or_404(
        ReviewTask.objects.select_related("author", "reviewer").prefetch_related("comments__author"),
        pk=pk,
    )
    comments = task.comments.all()

    if request.method == "POST":
        form = ReviewCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            return redirect("reviews:task_detail", pk=task.pk)
    else:
        form = ReviewCommentForm()

    return render(
        request,
        "reviews/task_detail.html",
        {"task": task, "comments": comments, "form": form},
    )


@login_required
def task_create(request):
    if request.method == "POST":
        form = ReviewTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.author = request.user
            if not task.reviewer:
                task.reviewer = request.user
            task.save()
            return redirect("reviews:task_detail", pk=task.pk)
    else:
        form = ReviewTaskForm(initial={"reviewer": request.user})

    return render(
        request,
        "reviews/task_form.html",
        {"form": form, "page_title": "Yangi Code Review vazifasi", "submit_label": "Saqlash"},
    )


@login_required
def task_update(request, pk: int):
    task = get_object_or_404(ReviewTask, pk=pk)
    if request.method == "POST":
        form = ReviewTaskForm(request.POST, instance=task)
        if form.is_valid():
            if not form.instance.author_id:
                form.instance.author = request.user
            form.save()
            return redirect("reviews:task_detail", pk=task.pk)
    else:
        form = ReviewTaskForm(instance=task)

    return render(
        request,
        "reviews/task_form.html",
        {"form": form, "page_title": "Vazifani tahrirlash", "submit_label": "Yangilash"},
    )


@login_required
def task_delete(request, pk: int):
    task = get_object_or_404(ReviewTask, pk=pk)
    if request.method == "POST":
        task.delete()
        return redirect("reviews:task_list")

    return render(request, "reviews/task_confirm_delete.html", {"task": task})
