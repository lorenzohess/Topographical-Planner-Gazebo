#!/bin/bash
# Screen capture of one X window with ffmpeg, for lattice_loop_gz.record. Operate it on the computer
# that has the display (in the distrobox container: through distrobox-host-exec).
#   x11_capture.sh start WINDOW_NAME OUT.mkv PIDFILE     raise the window, start ffmpeg in the background
#   x11_capture.sh stop PIDFILE                           stop ffmpeg (SIGINT), wait until the file is closed
set -e
case "$1" in
  start)
    WID=$(xdotool search --name "$2" | tail -1)
    [ -n "$WID" ] || { echo "no window named $2"; exit 1; }
    xdotool windowactivate --sync "$WID" 2>/dev/null || xdotool windowraise "$WID"
    eval "$(xwininfo -id "$WID" | awk '/Absolute upper-left X/{print "X="$4} /Absolute upper-left Y/{print "Y="$4} /Width:/{print "W="$2} /Height:/{print "H="$2}')"
    W=$((W / 2 * 2)); H=$((H / 2 * 2))
    setsid nohup ffmpeg -nostdin -y -loglevel error -f x11grab -framerate 25 -video_size "${W}x${H}" -i "${DISPLAY}+${X},${Y}" \
        -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p "$3" > "$4.log" 2>&1 &
    echo $! > "$4"
    echo "capturing window $WID ${W}x${H}+${X}+${Y} -> $3"
    ;;
  stop)
    P=$(cat "$2")
    kill -INT "$P" 2>/dev/null || true
    for i in $(seq 60); do kill -0 "$P" 2>/dev/null || break; sleep 0.5; done
    echo "stopped"
    ;;
esac
