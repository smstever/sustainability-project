from django.shortcuts import render, redirect

def start(request):
    # Router page for the flow (for now just send to interests)
    return redirect("onboarding:interests")

def interests(request):
    if request.method == "POST":
        # TODO: save later
        return redirect("onboarding:norms")
    return render(request, "onboarding/interests.html")

def norms(request):
    if request.method == "POST":
        # TODO: save later
        return redirect("home")
    return render(request, "onboarding/norms.html")
