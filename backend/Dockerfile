# Build de l'application avec Maven (inclut Java 21 Temurin)
FROM maven:3.9.6-eclipse-temurin-21-alpine
WORKDIR /app

# Téléchargement des dépendances en cache
COPY pom.xml .
RUN mvn dependency:go-offline -B || true

# Copie des sources et compilation
COPY src ./src
RUN mvn clean package -DskipTests

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "/app/target/distributed-storage-backend-1.0.0.jar"]
