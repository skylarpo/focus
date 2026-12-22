#!/bin/zsh
set -eu
cd "$(dirname "$0")"
umask 077
dir="$PWD/.local-broker"
mkdir -p "$dir"
ip=$(ifconfig en0 | awk '$1=="inet"{print $2; exit}')
case "$ip" in
  10.*|192.168.*|172.1[6-9].*|172.2[0-9].*|172.3[01].*) ;;
  *) echo "請先連上私人 Wi-Fi"; exit 1 ;;
esac
if [[ ! -s "$dir/password" ]]; then
    openssl rand -hex 12 > "$dir/password"
fi
password=$(cat "$dir/password")
printf 'focusguard:%s\n' "$password" > "$dir/users"
/opt/homebrew/bin/mosquitto_passwd -U "$dir/users"
cat > "$dir/mosquitto.conf" <<CONF
listener 1883 $ip
allow_anonymous false
password_file $dir/users
CONF
cat > local_mqtt_config.py <<CONF
BROKER = "$ip"
MQTT_USER = "focusguard"
MQTT_PASSWORD = "$password"
CONF
broker=/opt/homebrew/sbin/mosquitto
"$broker" -c "$dir/mosquitto.conf" --test-config
echo "僅供私人網路測試，未加密。Host $ip  Port 1883  帳號 focusguard"
if [[ "${1:-}" == "--check" ]]; then exit 0; fi
echo "請從 local_mqtt_config.py 查看連線設定"
echo "保持此視窗開啟，Control+C 停止"
exec "$broker" -c "$dir/mosquitto.conf" -v
