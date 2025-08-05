from django import forms

from .models import Job
from .models import JobApplication,JobSeekerProfile


class JobPostForm(forms.ModelForm):
    class Meta:
        model = Job
        exclude = ['posted_by', 'created_at']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'company_name': forms.TextInput(attrs={'class': 'form-input'}),
            'location': forms.TextInput(attrs={'class': 'form-input'}),
            'job_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-textarea'}),
            'requirements': forms.Textarea(attrs={'class': 'form-textarea'}),
            'salary': forms.TextInput(attrs={'class': 'form-input'}),
        }


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['cover_letter', 'cv', 'cover_letter_file']  # Include new fields
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'class': 'border p-2 rounded w-full',
                'placeholder': 'Write a brief cover letter...'
            }),
        }

    def clean_cv(self):
        cv = self.cleaned_data.get('cv')
        if cv:
            if not cv.name.endswith(('.pdf', '.doc', '.docx')):
                raise forms.ValidationError("Only PDF or Word documents are allowed.")
            if cv.size > 5 * 1024 * 1024:  # 5 MB limit
                raise forms.ValidationError("File too large (max 5MB).")
        return cv


#JobSeeker profile form

class JobSeekerProfileForm(forms.ModelForm):
    class Meta:
        model = JobSeekerProfile
        fields = [
            'phone', 
            'location',
            'portfolio_url',
            'professional_summary',
            'resume',
            'skills'
        ]
        widgets = {
            'professional_summary': forms.Textarea(attrs={'rows': 4}),
            'skills': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'React, Node.js, Python, AWS, ...'
            }),
        }