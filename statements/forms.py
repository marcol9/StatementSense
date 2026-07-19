from django import forms


class StatementUploadForm(forms.Form):
    file = forms.FileField(label="CSV Statement")

    def clean_file(self):
        f = self.cleaned_data["file"]
        if not f.name.lower().endswith(".csv"):
            raise forms.ValidationError("Only CSV files are accepted.")
        if f.size > 5 * 1024 * 1024:
            raise forms.ValidationError("File size must be under 5 MB.")
        return f
