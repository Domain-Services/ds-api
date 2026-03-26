# poetry setup

## install poetry

```bash
python3 -m venv {PATH_TO_VENV}
{PATH_TO_VENV}/bin/pip install -U pip setuptools
{PATH_TO_VENV}/bin/pip install poetry
```

now the poetry executable will be installed in `{PATH_TO_VENV}/bin/poetry`, set ts up how you like❤️🙏

## install project dependencies

```bash
poetry config virtualenvs.in-project true
poetry install
```

# Environment variables

| Name                               | Description                                                                                         |
| ---------------------------------- | --------------------------------------------------------------------------------------------------- |
| `AWX_TOKEN`                        | awx token for executing templates via the awx api                                                   |
| `AWX_URL`                          | url of awx                                                                                          |
| `AWX_CREATE_DNS_TEMPLATE_ID`       | self explainatory                                                                                   |
| `AWX_DELETE_DNS_TEMPLATE_ID`       | self explainatory                                                                                   |
| `AWX_CREATE_A_AND_PTR_TEMPLATE_ID` | self explainatory                                                                                   |
| `REQUESTS_CA_BUNDLE`               | path to a bundle of trusted CAs, this is a variable of the python requests library u can look ts up |
| `PSRP_USER`                        | username of the user whos credentials will be used to authenticate to the remote psrp server        |
| `PSRP_PASSWORD`                    | password of the user whos credentials will be used to authenticate to the remote psrp server        |
| `PSRP_SERVER`                      | fqdn of the psrp server, where the powershell scripts will be executed on                           |                                                           |

