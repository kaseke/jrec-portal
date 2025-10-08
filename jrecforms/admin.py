from django.contrib import admin

# Register your models here.
from django.contrib import admin
from jrecforms.models import Institution, CustomUser,Country,Reviewer,DetailofProposedResearch,Part3Form,Part4Form,Part5Form,Part6Form,ExecutiveSummary,ResearchStatus,SignatureAssurance


#class FacultyAdmin(admin.ModelAdmin):
 #   list_display = ('fname', )
  #  search_fields = ('fname',)




admin.site.register(CustomUser)
admin.site.register(DetailofProposedResearch)
admin.site.register(Part3Form)
admin.site.register(Part4Form)
admin.site.register(Part5Form)
admin.site.register(Part6Form)
admin.site.register(ExecutiveSummary)
admin.site.register(ResearchStatus)
admin.site.register(SignatureAssurance)
admin.site.register(Reviewer)
admin.site.register(Country)
admin.site.register(Institution)


