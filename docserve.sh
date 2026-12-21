set -x

for fic in $(ls *.md); do
    md_toc -p -s 3 github $fic
done

mdserve