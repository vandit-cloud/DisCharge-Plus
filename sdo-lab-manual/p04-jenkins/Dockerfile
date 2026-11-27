# Jenkins with Node.js and the plugins used in Practicals 4 and 5
FROM jenkins/jenkins:lts-jdk17

USER root
COPY --from=node:22-bookworm-slim /usr/local/bin/node /usr/local/bin/node
COPY --from=node:22-bookworm-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm
USER jenkins

# Skip the setup wizard (local lab machine only) and pre-install the plugins
ENV JAVA_OPTS=-Djenkins.install.runSetupWizard=false
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

# Jenkins URL (normally entered in the setup wizard); the CLI needs it
COPY jenkins.model.JenkinsLocationConfiguration.xml /usr/share/jenkins/ref/
