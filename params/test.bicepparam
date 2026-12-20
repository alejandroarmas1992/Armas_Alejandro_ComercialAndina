using '../main.bicep'

param environment = 'test'
param location = 'westus'
param resourcePrefix = 'stdevops'
param storageSku = 'Standard_LRS'
param blobDeleteRetentionDays = 30