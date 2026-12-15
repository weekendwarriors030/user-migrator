# Azure DevOps setup vars

Run the following commands to create var group for azure pipeline

```bash
source .env
export $(cat .env)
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

## Add test users to an Azure DevOps team

This command adds ten Azure DevOps organization users using plus-address aliases
derived from `EMAIL`, adds them to the team, and grants them the Azure DevOps team
administrator role. For the values below, it uses
`bart.noordsij+TEST-1@sogeti.com` through `bart.noordsij+TEST-10@sogeti.com`.
The mail provider must support plus addressing, and each alias must be usable by
the invited person to accept the Azure DevOps invitation.

`express` assigns Basic access, which Azure DevOps requires for team administrators.
`az devops user add` invites the email address into the organization; it doesn't
create a Microsoft Entra account for that address.

```bash
set -euo pipefail
source .env

COUNT=10
SUFFIX=-TEST-
EMAIL=bart.noordsij@sogeti.com

EMAIL_LOCAL="${EMAIL%@*}"
EMAIL_DOMAIN="${EMAIL#*@}"
for ((i = 1; i <= COUNT; i++)); do
  USER_EMAIL="${EMAIL_LOCAL}${SUFFIX}${i}@${EMAIL_DOMAIN}"
  echo "Adding ${USER_EMAIL} to Azure DevOps with Basic access"
  az devops user add \
    --email-id "$USER_EMAIL" \
    --license-type express \
    --send-email-invite true \
    --org "$ADO_ORG_URL" \
    --output none
done
```
