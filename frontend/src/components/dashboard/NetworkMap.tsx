import { useState } from "react";
import { Map, Maximize2, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { api } from "@/services/api";

export function NetworkMapButton() {
  const [open, setOpen] = useState(false);
  const [fullscreen, setFullscreen] = useState(false);
  const [hasError, setHasError] = useState(false);

  const mapUrl = api.getNetworkMapUrl();

  return (
    <>
      <Button
        variant="outline"
        size="sm"
        onClick={() => { setOpen(true); setHasError(false); }}
        className="border-border hover:border-primary/50 hover:bg-primary/5 text-muted-foreground hover:text-primary transition-all"
      >
        <Map className="w-3.5 h-3.5 mr-2" />
        Network Map
      </Button>

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className={`bg-card border-border ${fullscreen ? "max-w-[95vw] h-[90vh]" : "max-w-3xl h-[70vh]"} flex flex-col p-0 gap-0`}>
          <DialogHeader className="p-4 border-b border-border/50 flex flex-row items-center justify-between shrink-0">
            <DialogTitle className="font-display text-foreground">Network Map</DialogTitle>
            <div className="flex items-center gap-1">
              <button
                onClick={() => setFullscreen(!fullscreen)}
                className="p-1.5 rounded-md hover:bg-secondary/60 text-muted-foreground transition-colors"
              >
                <Maximize2 className="w-4 h-4" />
              </button>
            </div>
          </DialogHeader>
          <div className="flex-1 relative">
            {hasError ? (
              <div className="absolute inset-0 flex items-center justify-center text-muted-foreground">
                <div className="text-center">
                  <Map className="w-10 h-10 mx-auto mb-2 opacity-30" />
                  <p className="text-sm">Network map is currently unavailable</p>
                  <p className="text-xs mt-1 opacity-60">Ensure the backend is running</p>
                </div>
              </div>
            ) : (
              <iframe
                src={mapUrl}
                className="w-full h-full border-0"
                title="Network Map"
                onError={() => setHasError(true)}
              />
            )}
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
