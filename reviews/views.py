from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ReviewCommentForm, ReviewTaskForm
from .models import ReviewTask


@login_required
def task_list(request):
    status_filter = request.GET.get("status", "")
    tasks = ReviewTask.objects.select_related("author", "reviewer")
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    return render(
        request,
        "reviews/task_list.html",
        {
            "tasks": tasks,
            "status_filter": status_filter,
            "status_choices": ReviewTask.Status.choices,
        },
    )


@login_required
def task_create(request):
    if request.method == "POST":
        form = ReviewTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.author = request.user
            task.save()
            return redirect("reviews:task_detail", pk=task.pk)
    else:
        form = ReviewTaskForm()
    return render(request, "reviews/task_form.html", {"form": form, "mode": "Yaratish"})


@login_required
def task_detail(request, pk: int):
    task = get_object_or_404(
        ReviewTask.objects.select_related("author", "reviewer").prefetch_related(
            "comments__author"
        ),
        pk=pk,
    )
    if request.method == "POST":
        comment_form = ReviewCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            return redirect("reviews:task_detail", pk=task.pk)
    else:
        comment_form = ReviewCommentForm()

    return render(
        request,
        "reviews/task_detail.html",
        {"task": task, "comment_form": comment_form},
    )


@login_required
def task_update(request, pk: int):
    task = get_object_or_404(ReviewTask, pk=pk)
    if request.method == "POST":
        form = ReviewTaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect("reviews:task_detail", pk=task.pk)
    else:
        form = ReviewTaskForm(instance=task)
    return render(
        request, "reviews/task_form.html", {"form": form, "mode": "Tahrirlash"}
    )


@login_required
def task_delete(request, pk: int):
    task = get_object_or_404(ReviewTask, pk=pk)
    if request.method == "POST":
        task.delete()
        return redirect("reviews:task_list")
    return render(request, "reviews/task_confirm_delete.html", {"task": task})
