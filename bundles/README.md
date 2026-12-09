# Testing bundles

Start multipass VM

```
make up
```

Build charm for the base of the bundle you want to deploy
(`UBUNTU_BASE` defaults to `26.04`; one of `22.04`, `24.04`, `26.04`)

```
make build UBUNTU_BASE=26.04
```

Deploy testing bundle matching the base (`jammy.yaml`, `noble.yaml`, `resolute.yaml`)

```
cd bundles

juju deploy ./resolute.yaml

watch-juju
```

Test if cmatrix got installed

```
juju ssh cmatrix/0 -- cmatrix
```

Checking logs during deploy
```
juju debug-log --include cmatrix
```

Testing config update
```
juju config cmatrix playbook

# Updating configured playbook with contents of playbook.yaml
juju config cmatrix playbook="@playbook.yaml"
```
