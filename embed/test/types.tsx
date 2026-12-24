// Compiled, never run: the published types accept the guide's examples.
import { Action, AuthStatus, BoardEmbed, embedBoard, EmbedEvent, HostEvent, init, ItemEmbed, logout } from "ains-project-mate-embed";
import { BoardEmbed as Board, useEmbedRef } from "ains-project-mate-embed/react";

init({
  host: "https://api.example.com", embedId: "e0123456789abcdef", getAuthToken: async () => "t",
  customizations: { style: { variables: { accent: "#0b5fff" } }, content: { strings: { "status.backlog": "To do", "ui.add": { text: "New", tip: "Add a task" } } } },
}).on(AuthStatus.Failure, (why) => console.log(why));
const board = new BoardEmbed("#board", { hiddenActions: [Action.Remove, "move"], frameParams: { height: 640 } })
  .on(EmbedEvent.ItemSelect, ({ id }) => console.log(id)).render();
void board.trigger(HostEvent.Navigate, { view: "list" }).then((ok: boolean) => ok);
new ItemEmbed("#item", { itemId: "PM-1" });
// @ts-expect-error an item needs its id
new ItemEmbed("#item");
// @ts-expect-error not an action
new BoardEmbed("#board", { hiddenActions: ["fly"] });
embedBoard(document.body).trigger("refresh");
logout();

export function Page() {
  const ref = useEmbedRef();
  return <Board ref={ref} style={{ height: 640 }} hiddenActions={[Action.Remove]} onItemSelect={({ id }) => ref.current?.trigger(HostEvent.Navigate, { view: "item", item_id: id })} />;
}
