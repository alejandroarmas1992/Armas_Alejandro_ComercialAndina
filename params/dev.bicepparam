using '../main.bicep'

param environment = 'dev'
param location = 'westus'
param resourcePrefix = 'stdevops'
param storageSku = 'Standard_ZRS'
param blobDeleteRetentionDays = 7
