# Lavalink with a youtube-plugin built from source.
#
# youtube-plugin hardcodes the ANDROID_VR client version 1.60.19, and YouTube
# bot-checks that version: every playback fails with "This video requires
# login". 1.65.10 plays with no other change (lavalink-devs/youtube-source
# issue #255). No release or snapshot carries the bump, and the plugin config
# cannot set a client version, so this image builds the plugin itself.
#
# Remove this build when a youtube-source release sets AndroidVr.CLIENT_VERSION
# to 1.65.10 or later: declare that release in application.yml instead.

FROM eclipse-temurin:17-jdk-alpine AS youtube-plugin

# e41dd95 is the newest upstream commit. It also fixes the visitor id, which
# 1.18.2 never refreshes after its first ten minutes.
ARG YOUTUBE_SOURCE_COMMIT=e41dd95f8bd134b51e75080fb28cc805fecb431a
ARG ANDROID_VR_CLIENT_VERSION=1.65.10

RUN apk add --no-cache git

WORKDIR /src
# The build reads its version from git, so the source must be a git checkout.
RUN git init --quiet \
    && git remote add origin https://github.com/lavalink-devs/youtube-source.git \
    && git fetch --quiet --depth 1 origin "$YOUTUBE_SOURCE_COMMIT" \
    && git checkout --quiet FETCH_HEAD

ARG ANDROID_VR_SOURCE=common/src/main/java/dev/lavalink/youtube/clients/AndroidVr.java
RUN sed -i -E \
        "s/(CLIENT_VERSION = )\"[0-9.]+\"/\1\"$ANDROID_VR_CLIENT_VERSION\"/" \
        "$ANDROID_VR_SOURCE" \
    && grep -q "CLIENT_VERSION = \"$ANDROID_VR_CLIENT_VERSION\"" "$ANDROID_VR_SOURCE"

RUN ./gradlew :plugin:jar --no-daemon --quiet \
    && mkdir /plugins \
    && cp plugin/build/libs/youtube-plugin-*.jar /plugins/


FROM ghcr.io/lavalink-devs/lavalink:4.2.2-alpine

# Lavalink loads every jar in ./plugins and downloads the plugins that
# application.yml declares into the same directory, so the directory must
# belong to the container user.
COPY --from=youtube-plugin --chown=lavalink /plugins /opt/Lavalink/plugins
