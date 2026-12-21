#!/bin/tgui-bash

set -u

xpdr_all=$(grep -E ^"xpdr = " $PREFIX/etc/net2gdl90.conf | sed "s/xpdr\s*=\s*//" | sed s/\"//g)
IFS=',' read -r -a xpdrs <<< "$xpdr_all"

grep -E ^"app_navigation_activity_class = " $PREFIX/etc/net2gdl90.conf > /dev/null 2>&1
if [ $? -eq 0 ]; then
  app_navigation_activity_class=$(grep -E ^"app_navigation_activity_class = " $PREFIX/etc/net2gdl90.conf | sed "s/app_navigation_activity_class\s* =\s*//" | sed s/\"//g)
fi

grep -E ^"app_1_activity_class = " $PREFIX/etc/net2gdl90.conf > /dev/null 2>&1
if [ $? -eq 0 ]; then
  app_1_activity_class=$(grep -E ^"app_1_activity_class = " $PREFIX/etc/net2gdl90.conf | sed "s/app_1_activity_class\s* =\s*//" | sed s/\"//g)
fi

grep -E ^"app_2_activity_class = " $PREFIX/etc/net2gdl90.conf > /dev/null 2>&1
if [ $? -eq 0 ]; then
  app_2_activity_class="$(grep -E ^'app_2_activity_class = ' $PREFIX/etc/net2gdl90.conf | sed 's/app_2_activity_class\s* =\s*//' | sed s/\"//g)"
fi

grep -E ^"cli_arguments = " $PREFIX/etc/net2gdl90.conf > /dev/null 2>&1
if [ $? -eq 0 ]; then
  cli_arguments="$(grep -E ^'cli_arguments = ' $PREFIX/etc/net2gdl90.conf | sed 's/cli_arguments\s* =\s*//' | sed s/\"//g)"
else
  cli_arguments=""
fi

declare -A aparams=([$tgc_activity_dialog]="true")
declare -a activity=()
tg_activity_new aparams activity
aid="${activity[0]}"

declare -A params=()

layout="$(tg_create_linear "$aid" params)"

params[$tgc_create_text]="Net2GDL90 launcher"
tv_titre="$(tg_create_text "$aid" params "$layout")"

rg="$(tg_create_radio_group "$aid" params "$layout")"

i=0
for xpdr in "${xpdrs[@]}"; do
  params[$tgc_create_text]="$xpdr"
  if [ $i -eq 0 ]; then
    params[$tgc_create_checked]="true"
  fi
  rb[$i]="$(tg_create_radio "$aid" params "$rg")"

  unset "params[$tgc_create_checked]"
  i=$((i+1))
done


params[$tgc_create_text]="Run now"
bt="$(tg_create_button "$aid" params "$layout")"

choix_actuel="Option 1"

while true; do
  ev="$(tg_msg_recv_event_blocking)"
  etype="$(tg_event_type "$ev")"

  if [ "$etype" = "$tgc_ev_stop" ]; then
    exit 0
  fi

  if [ "$etype" = "$tgc_ev_selected" ] && [ "$(tg_event_aid "$ev")" = "$aid" ] && [ "$(tg_event_id "$ev")" = "$rg" ]; then
    selected_id="$(echo "$ev" | jq -r '.value.selected // empty')"
  fi

  if [ "$etype" = "$tgc_ev_click" ] && [ "$(tg_event_aid "$ev")" = "$aid" ] && [ "$(tg_event_id "$ev")" = "$bt" ]; then
    a=0
    for bt in "${rb[@]}"; do
      if [ "$selected_id" = "$bt" ]; then
	param="${xpdrs[$a]:0:6}"
      fi
    a=$((a+1))
    done
    # Close dialogbox
    tg_activity_finish "$aid" 2>/dev/null || true
    # LAunch applicaitons if defined in configuration file
    # Launch app 1
    if [ -v app_1_activity_class ]; then
      am start --user 0 -n $app_1_activity_class > /dev/null 2>&1
      sleep 10
    fi
    # Launch app 2
    if [ -v app_2_activity_class ]; then
      am start --user 0 -n $app_2_activity_class > /dev/null 2>&1
      sleep 10
    fi
    # Launch navigation application
    if [ -v app_navigation_activity_class ]; then
      am start --user 0 -n $app_navigation_activity_class > /dev/null 2>&1
    fi
    cd $PREFIX/opt
    # Run net2gdl90
    python net2gdl90.py -e "$param" $cli_arguments
    exit 0
  fi
done
