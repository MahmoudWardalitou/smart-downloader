FROM nginx:alpine

# Remove the old default config
RUN rm /etc/nginx/conf.d/default.conf

# Copy our custom config for the proxy
COPY nginx/nginx.conf /etc/nginx/conf.d/

# Copy all project files (including index.html from the root)
COPY . /usr/share/nginx/html/

EXPOSE 80