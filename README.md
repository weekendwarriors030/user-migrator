# Azure DevOps setup vars

Run the following commands to create var group for azure pipeline

```bash
source .env
#ADO_ORG=$ORG
GH_ORG=$ORG
VAR_GROUP_NAME=user-migration-group

az extension add --name azure-devops
az devops configure --defaults organization="$ADO_ORG_URL" project="$ADO_PROJECT"

GROUP_ID=$(az pipelines variable-group create \
  --name $VAR_GROUP_NAME \
  --org "$ADO_ORG_URL" \
  --project "$ADO_PROJECT" \
  --authorize false \
  --variables \
    "ADO_ORG=$ADO_ORG" \
    "ADO_ORG_URL=$ADO_ORG_URL" \
    "ADO_PROJECT=$ADO_PROJECT" \
    "GH_ORG=$GH_ORG" \
    "ENV_USER_CONTAINS=$ENV_USER_CONTAINS" \
  --query id -o tsv)

echo $GROUP_ID

AZURE_DEVOPS_EXT_PIPELINE_VAR_ADO_PAT="$ADO_PAT" \
  az pipelines variable-group variable create \
    --group-id "$GROUP_ID" --name ADO_PAT --secret true \
    --org "$ADO_ORG_URL" --project "$ADO_PROJECT"
    
AZURE_DEVOPS_EXT_PIPELINE_VAR_GH_PAT="$GH_PAT" \
  az pipelines variable-group variable create \
    --group-id "$GROUP_ID" --name GH_PAT --secret true \
    --org "$ADO_ORG_URL" --project "$ADO_PROJECT"

```
